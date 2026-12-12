import { useEffect, useState } from "react";
import {
  createLabTest,
  getBatches,
  getLabSpc,
  getLabTests,
  getProductionOrders,
  importGcCsv,
  type SpcPoint,
  type SpcResult,
  type User,
} from "../api";
import AlertBanner, { type AlertTone } from "../components/ui/AlertBanner";
import EmptyState from "../components/ui/EmptyState";
import PageHeader from "../components/ui/PageHeader";
import Pagination from "../components/ui/Pagination";
import StatusBadge from "../components/ui/StatusBadge";
import { KET_QUA_CCP, LOAI_KIEM_NGHIEM, nhan } from "../labels";
import { canWrite, roleHint } from "../roles";
import { shortRef, sortByRef } from "../shortRef";

type Props = { user: User };
type Notice = { tone: AlertTone; title: string; text: string };

function formatMetric(value: number | null) {
  return value == null ? "—" : value.toFixed(3);
}

const SPC_CASES = [
  { id: "", label: "Tất cả trường hợp" },
  { id: "1", label: "1 — Giá trị ổn định" },
  { id: "2", label: "2 — Dao động nhẹ" },
  { id: "3", label: "3 — Gần giới hạn" },
  { id: "4", label: "4 — Vượt giới hạn trên" },
  { id: "5", label: "5 — Thấp hơn giới hạn dưới" },
] as const;

function lotLabel(row: Record<string, unknown>): string {
  if (row.batch_no === "NVL-GC-001") return "Lô mẫu, không có trong kho";
  if (row.batch_no) return shortRef(String(row.batch_no));
  if (row.order_no) return `Mẻ ${shortRef(String(row.order_no))}`;
  return "—";
}

function productLabel(row: Record<string, unknown>): string {
  const name = row.material_name ? String(row.material_name) : "";
  const code = row.material_code ? String(row.material_code) : "";
  if (name && code) return `${name} · ${code}`;
  return name || code || "—";
}

function liveVerdict(kind: "oil" | "product", raw: string): { title: string; detail: string } {
  const value = parseMetric(raw);
  if (value === null) {
    return {
      title: "Chưa nhập số",
      detail: kind === "oil" ? "Điền chỉ số C14 của lô dầu quế." : "Điền hàm lượng % của thành phẩm hoặc mẻ.",
    };
  }
  if (value === "bad" || value < 0) return { title: "Không lưu", detail: "Chỉ nhập số lớn hơn hoặc bằng 0." };
  if (kind === "oil") {
    if (value >= 13.02 && value <= 14.39) return { title: "Đạt", detail: "Chỉ số C14 nằm trong khoảng cho phép." };
    return { title: "Không đạt", detail: "Vẫn lưu. Chỉ số C14 nằm ngoài khoảng cho phép." };
  }
  if (value > 99) return { title: "Đạt", detail: "Hàm lượng trên 99%." };
  return { title: "Không đạt", detail: "Vẫn lưu. Hàm lượng không trên 99%." };
}

function parseMetric(raw: string): number | null | "bad" {
  const text = raw.trim().replace(",", ".");
  if (!text) return null;
  const value = Number(text);
  return Number.isFinite(value) ? value : "bad";
}

function manualEntryError(c14: string, tCa: string, materialCode: string, hasOrder: boolean): string | null {
  const c14n = parseMetric(c14);
  const tcan = parseMetric(tCa);
  if (c14n === "bad") return "Chỉ số C14 phải là số.";
  if (tcan === "bad") return "Hàm lượng % phải là số.";
  if (typeof c14n === "number" && c14n < 0) return "Chỉ số C14 không được âm.";
  if (typeof tcan === "number" && tcan < 0) return "Hàm lượng % không được âm.";
  if (c14n !== null && tcan !== null) {
    return "Chỉ điền một ô. Dầu quế điền chỉ số C14. Thành phẩm và mẻ điền hàm lượng %.";
  }
  const oil = materialCode.startsWith("NVL");
  const product = materialCode.startsWith("TP") || materialCode.startsWith("BTP") || (!materialCode && hasOrder);
  if (oil && c14n === null) return "Lô dầu quế: điền chỉ số C14, để trống hàm lượng %.";
  if (product && tcan === null) return "Thành phẩm hoặc mẻ: điền hàm lượng %, để trống chỉ số C14.";
  if (oil && tcan !== null) return "Lô dầu quế chỉ điền chỉ số C14.";
  if (product && c14n !== null) return "Thành phẩm hoặc mẻ chỉ điền hàm lượng %.";
  return null;
}

type SpcView = {
  status: "ok" | "insufficient_data";
  mean: number | null;
  stdDev: number | null;
  ucl: number | null;
  lcl: number | null;
  points: SpcPoint[];
};

type Conclusion = { tone: AlertTone; title: string; text: string };

function populationStdev(values: number[], mean: number) {
  if (values.length === 0) return 0;
  const variance = values.reduce((sum, value) => sum + (value - mean) ** 2, 0) / values.length;
  return Math.sqrt(variance);
}

function isClose(left: number, right: number) {
  const tolerance = Math.sqrt(Number.EPSILON) * Math.max(1, Math.abs(left), Math.abs(right));
  return Math.abs(left - right) <= tolerance;
}

function evaluateSpc(points: SpcPoint[]): SpcView {
  if (points.length < 10) {
    return {
      status: "insufficient_data",
      mean: null,
      stdDev: null,
      ucl: null,
      lcl: null,
      points: points.map((point) => ({ ...point, out_of_control: false })),
    };
  }
  const baseline = points.slice(0, -1).map((point) => point.value);
  const mean = baseline.reduce((sum, value) => sum + value, 0) / baseline.length;
  const stdDev = populationStdev(baseline, mean);
  const ucl = mean + 3 * stdDev;
  const lcl = mean - 3 * stdDev;
  return {
    status: "ok",
    mean,
    stdDev,
    ucl,
    lcl,
    points: points.map((point) => ({
      ...point,
      out_of_control: stdDev === 0 ? !isClose(point.value, mean) : point.value < lcl || point.value > ucl,
    })),
  };
}

function longestStrictRun(values: number[], upward: boolean) {
  let run = 1;
  let best = 1;
  for (let index = 1; index < values.length; index += 1) {
    const delta = values[index] - values[index - 1];
    const continues = upward ? delta > 0 : delta < 0;
    run = continues ? run + 1 : 1;
    if (run > best) best = run;
  }
  return best;
}

function buildConclusions(view: SpcView): Conclusion[] {
  if (view.status !== "ok" || view.mean == null || view.stdDev == null) return [];
  const items: Conclusion[] = [];
  const outside = view.points.filter((point) => point.out_of_control);
  if (outside.length > 0) {
    const above = outside.filter((point) => view.ucl != null && point.value > view.ucl).length;
    const below = outside.filter((point) => view.lcl != null && point.value < view.lcl).length;
    items.push({
      tone: "danger",
      title: "Có điểm vượt giới hạn",
      text: `Phát hiện ${outside.length} điểm ngoài giới hạn kiểm soát (${above} điểm trên UCL, ${below} điểm dưới LCL). Cần kiểm tra nguyên nhân và đánh giá lô sản xuất.`,
    });
  }
  const values = view.points.map((point) => point.value);
  const rising = longestStrictRun(values, true);
  const falling = longestStrictRun(values, false);
  if (rising >= 6 || falling >= 6) {
    const detail =
      rising >= 6 && falling >= 6
        ? `Có ${rising} điểm liên tiếp tăng và ${falling} điểm liên tiếp giảm.`
        : rising >= 6
          ? `Có ${rising} điểm liên tiếp tăng.`
          : `Có ${falling} điểm liên tiếp giảm.`;
    items.push({
      tone: "warning",
      title: "Có xu hướng biến động bất thường",
      text: `${detail} Cần tiếp tục theo dõi.`,
    });
  }
  const near = view.points.filter((point) => {
    if (point.out_of_control || view.mean == null || view.stdDev == null || view.stdDev === 0) return false;
    return Math.abs(point.value - view.mean) >= 2 * view.stdDev;
  });
  if (near.length > 0) {
    items.push({
      tone: "warning",
      title: "Có điểm gần giới hạn",
      text: `${near.length} điểm nằm sát giới hạn (từ 2σ trở lên) nhưng vẫn giữa UCL và LCL. Cần tiếp tục theo dõi.`,
    });
  }
  if (items.length === 0) {
    items.push({
      tone: "success",
      title: "Kết quả nằm trong giới hạn kiểm soát",
      text: "Quá trình đang ổn định.",
    });
  }
  return items;
}

function fileStamp(value: string) {
  const match = value.match(/\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}/);
  return match ? match[0] : value;
}

function fileValue(value: number) {
  return String(value);
}

function SpcChart({ result, analyteCode }: { result: SpcView; analyteCode: string }) {
  const [active, setActive] = useState<number | null>(null);
  if (result.status !== "ok" || result.points.length === 0) return null;
  const values = result.points.map((point) => point.value);
  const controlValues = [result.lcl, result.ucl, result.mean].filter(
    (value): value is number => value != null,
  );
  const min = Math.min(...values, ...controlValues);
  const max = Math.max(...values, ...controlValues);
  const range = max - min || 1;
  const x = (index: number) =>
    42 + (index * 636) / Math.max(1, result.points.length - 1);
  const y = (value: number) => 210 - ((value - min) / range) * 168;
  const line = result.points.map((point, index) => `${x(index)},${y(point.value)}`).join(" ");
  const showNumbers = result.points.length <= 16;
  const useFileRows = showNumbers && result.points.every((item) => item.source_line);
  const point = active == null ? null : result.points[active];
  const tipLeft = point == null ? 0 : x(active ?? 0);
  const tipAbove = point != null && y(point.value) > 88;
  const rows = point == null
    ? []
    : [
        ["batch_no", point.batch_no],
        ["san_pham", point.product || "—"],
        ["analyte", analyteCode],
        ["value", fileValue(point.value)],
        ["tested_at", fileStamp(point.tested_at)],
        ["case", point.case || "—"],
      ];

  return (
    <div className="spc-chart-wrap" onMouseLeave={() => setActive(null)}>
      <svg className="spc-chart" viewBox="0 0 720 260" role="img" aria-labelledby="spc-chart-title">
        <title id="spc-chart-title">Biểu đồ kiểm soát SPC cho {analyteCode}</title>
        {[result.ucl, result.mean, result.lcl].map((value, index) =>
          value == null ? null : (
            <line
              key={`${index}-${value}`}
              x1="42"
              x2="678"
              y1={y(value)}
              y2={y(value)}
              className={index === 1 ? "spc-chart__mean" : "spc-chart__limit"}
            />
          ),
        )}
        <polyline points={line} className="spc-chart__series" />
        {result.points.map((item, index) => (
          <g key={`${item.tested_at}-${index}`} onMouseEnter={() => setActive(index)}>
            <circle className="spc-chart__hit" cx={x(index)} cy={y(item.value)} r="14" />
            <circle
              cx={x(index)}
              cy={y(item.value)}
              r={active === index || item.out_of_control ? 5.5 : 3.5}
              fill={item.out_of_control ? "var(--color-danger)" : "var(--color-ok)"}
              stroke={active === index ? "var(--color-heading)" : "none"}
              strokeWidth="2"
            />
            {showNumbers && (
              <text x={x(index)} y="248" textAnchor="middle" className="spc-chart__label">
                {useFileRows ? item.source_line : index + 1}
              </text>
            )}
          </g>
        ))}
        {!showNumbers && (
          <>
            <text x="42" y="248" className="spc-chart__label">Cũ nhất</text>
            <text x="678" y="248" textAnchor="end" className="spc-chart__label">Mới nhất</text>
          </>
        )}
      </svg>
      {useFileRows && <p className="spc-chart__caption">Số dưới mỗi chấm là dòng trong file Excel.</p>}
      {point != null && active != null && (
        <div
          className={`spc-tip${tipAbove ? "" : " spc-tip--below"}${tipLeft > 480 ? " spc-tip--end" : ""}`}
          style={{ left: `${(tipLeft / 720) * 100}%`, top: `${(y(point.value) / 260) * 100}%` }}
        >
          <strong>{point.source_line ? `Dòng ${point.source_line}` : "Không có trong file"}</strong>
          <dl>
            {rows.map(([name, value]) => (
              <div key={name}>
                <dt>{name}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
      )}
    </div>
  );
}

export default function Lab({ user }: Props) {
  const [tab, setTab] = useState<"manual" | "gc">("manual");
  const [tests, setTests] = useState<Record<string, unknown>[]>([]);
  const [batches, setBatches] = useState<{ id: number; batch_no: string; material_code?: string; material_name?: string }[]>([]);
  const [orders, setOrders] = useState<{ id: number; order_no: string }[]>([]);
  const [batchId, setBatchId] = useState("");
  const [orderId, setOrderId] = useState("");
  const [c14, setC14] = useState("");
  const [tCa, setTCa] = useState("");
  const [gcData, setGcData] = useState("");
  const [notice, setNotice] = useState<Notice | null>(null);
  const [gcFile, setGcFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string[]>([]);
  const [importing, setImporting] = useState(false);
  const [analyte, setAnalyte] = useState<"C14" | "tCA">("C14");
  const [spcCase, setSpcCase] = useState("");
  const [spc, setSpc] = useState<SpcResult | null>(null);
  const [spcLoading, setSpcLoading] = useState(false);
  const [resultPage, setResultPage] = useState(1);
  const allowed = canWrite(user, "lab");
  const canImport = ["lab", "admin"].includes(user.role);

  async function reload() {
    const [t, b, o] = await Promise.all([getLabTests(), getBatches(true), getProductionOrders()]);
    setTests(
      [...t].sort((a, b) => {
        const time = String(b.created_at).localeCompare(String(a.created_at));
        if (time !== 0) return time;
        return Number(b.id) - Number(a.id);
      }),
    );
    setBatches(sortByRef(b, (row) => row.batch_no, (row) => row.id));
    setOrders(sortByRef(o, (row) => row.order_no, (row) => row.id));
  }

  useEffect(() => {
    reload().catch((error) =>
      setNotice({
        tone: "danger",
        title: "Không thể tải dữ liệu Lab",
        text: error instanceof Error ? error.message : "Vui lòng thử lại.",
      }),
    );
  }, []);

  useEffect(() => {
    if (tab !== "gc") return;
    void loadSpc();
    // Tải lại chuỗi dữ liệu khi người dùng đổi tab hoặc analyte.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab, analyte]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setNotice(null);
    if (!batchId && !orderId) {
      setNotice({
        tone: "warning",
        title: "Thiếu đối tượng kiểm nghiệm",
        text: "Vui lòng chọn lô hàng hoặc mẻ sản xuất.",
      });
      return;
    }
    const materialCode = batches.find((row) => String(row.id) === batchId)?.material_code ?? "";
    const blocked = manualEntryError(c14, tCa, materialCode, Boolean(orderId));
    if (blocked) {
      setNotice({ tone: "warning", title: "Chưa lưu", text: blocked });
      return;
    }
    const c14n = parseMetric(c14);
    const tcan = parseMetric(tCa);
    try {
      await createLabTest({
        batch_id: batchId ? Number(batchId) : undefined,
        order_id: orderId ? Number(orderId) : undefined,
        test_type: "GC",
        gc_data: gcData || undefined,
        c14: typeof c14n === "number" ? c14n : undefined,
        t_ca_percent: typeof tcan === "number" ? tcan : undefined,
      });
      await reload();
      setNotice({
        tone: "success",
        title: "Đã lưu kết quả",
        text: "Kết quả kiểm nghiệm đã được cập nhật.",
      });
    } catch (err) {
      setNotice({
        tone: "danger",
        title: "Không thể lưu kết quả",
        text: err instanceof Error ? err.message : "Có lỗi xảy ra.",
      });
    }
  }

  async function handleFileChange(file: File | null) {
    setGcFile(file);
    setPreview([]);
    setNotice(null);
    if (!file) return;
    if (file.name.toLowerCase().endsWith(".xlsx")) {
      setPreview([
        `Tệp Excel: ${file.name}.`,
        "Sheet DuLieu: batch_no là số lô, san_pham là tên sản phẩm.",
        "File mẫu: mọi dòng là lô NVL-GC-001, sản phẩm Tinh dầu quế (NVL-QUE).",
        "C14 là chỉ số dầu quế. tCA là hàm lượng %. case là trường hợp 1–5 trên biểu đồ.",
        "Sheet HuongDan giải thích từng cột.",
      ]);
      return;
    }
    try {
      const text = await file.text();
      setPreview(text.split(/\r?\n/).filter(Boolean).slice(0, 6));
    } catch {
      setNotice({
        tone: "danger",
        title: "Không thể đọc tệp",
        text: "Vui lòng chọn lại tệp CSV mã hóa UTF-8.",
      });
    }
  }

  async function handleGcImport(e: React.FormEvent) {
    e.preventDefault();
    setNotice(null);
    if (!gcFile) {
      setNotice({ tone: "warning", title: "Chưa chọn tệp", text: "Vui lòng chọn tệp CSV GC." });
      return;
    }
    setImporting(true);
    try {
      const result = await importGcCsv(gcFile);
      if (result.duplicate) {
        setNotice({
          tone: "info",
          title: "Tệp đã được nhập",
          text: `Không tạo dữ liệu trùng. Tệp gốc có ${result.row_count} dòng.`,
        });
      } else if (result.errors && result.errors.length > 0) {
        setNotice({
          tone: "warning",
          title: `Đã nhập ${result.imported} dòng, ${result.errors.length} dòng không lưu`,
          text: result.errors.slice(0, 4).join(" "),
        });
      } else {
        setNotice({
          tone: "success",
          title: "Import GC thành công",
          text: `Đã nhập ${result.imported} kết quả kiểm nghiệm.`,
        });
      }
      await Promise.all([reload(), loadSpc()]);
    } catch (error) {
      setNotice({
        tone: "danger",
        title: "Import thất bại — không có dòng nào được lưu",
        text: error instanceof Error ? error.message : "Tệp không hợp lệ.",
      });
    } finally {
      setImporting(false);
    }
  }

  async function loadSpc() {
    setSpcLoading(true);
    try {
      setSpc(await getLabSpc(analyte, 200));
    } catch (error) {
      setSpc(null);
      setNotice({
        tone: "danger",
        title: "Không thể tải SPC",
        text: error instanceof Error ? error.message : "Vui lòng thử lại.",
      });
    } finally {
      setSpcLoading(false);
    }
  }

  const spcPoints = (spc?.points ?? []).filter((point) => {
    if (point.source_line == null) return false;
    return !spcCase || point.case === spcCase;
  });
  const spcView = spc ? evaluateSpc(spcPoints) : null;
  const conclusions = spcView ? buildConclusions(spcView) : [];
  const materialCode = batches.find((row) => String(row.id) === batchId)?.material_code ?? "";
  const metric: "oil" | "product" | null = orderId
    ? "product"
    : batchId
      ? materialCode.startsWith("NVL")
        ? "oil"
        : "product"
      : null;
  const entryError = batchId || orderId ? manualEntryError(c14, tCa, materialCode, Boolean(orderId)) : null;
  const verdict = metric
    ? liveVerdict(metric, metric === "oil" ? c14 : tCa)
    : { title: "Chưa chọn lô", detail: "Chọn lô bên trái và nhập một số. Ô này báo Đạt hay Không đạt trước khi bấm Lưu." };
  const targetValue = batchId ? `b:${batchId}` : orderId ? `o:${orderId}` : "";
  const oilBatches = batches.filter(
    (row) => (row.material_code ?? "").startsWith("NVL") && row.batch_no !== "NVL-GC-001",
  );
  const productBatches = batches.filter((row) => {
    const code = row.material_code ?? "";
    return code.startsWith("TP") || code.startsWith("BTP");
  });
  const resultPageSize = 10;
  const resultPages = Math.max(1, Math.ceil(tests.length / resultPageSize));
  const resultPageSafe = Math.min(resultPage, resultPages);
  const resultRows = tests.slice((resultPageSafe - 1) * resultPageSize, resultPageSafe * resultPageSize);

  function chooseTarget(value: string) {
    setNotice(null);
    if (value.startsWith("b:")) {
      const id = value.slice(2);
      setBatchId(id);
      setOrderId("");
      const code = batches.find((row) => String(row.id) === id)?.material_code ?? "";
      if (code.startsWith("NVL")) setTCa("");
      else setC14("");
      return;
    }
    if (value.startsWith("o:")) {
      setOrderId(value.slice(2));
      setBatchId("");
      setC14("");
      return;
    }
    setBatchId("");
    setOrderId("");
  }

  return (
    <div className="page-shell lab-page">
      <PageHeader
        title="Kiểm nghiệm"
        description="Một lô thì nhập một số. Nhiều số từ máy thì đưa file vào."
      />

      <div className="page-tabs" role="tablist" aria-label="Cách nhập kết quả">
        <button
          type="button"
          role="tab"
          aria-selected={tab === "manual"}
          className={tab === "manual" ? "active" : ""}
          onClick={() => setTab("manual")}
        >
          Kiểm một lô
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === "gc"}
          className={tab === "gc" ? "active" : ""}
          onClick={() => setTab("gc")}
        >
          Đưa file từ máy
        </button>
      </div>

      {!allowed && (
        <AlertBanner tone="warning" title="Quyền chỉ xem">
          {roleHint("lab")}
        </AlertBanner>
      )}
      {notice && (
        <AlertBanner tone={notice.tone} title={notice.title} onClose={() => setNotice(null)}>
          {notice.text}
        </AlertBanner>
      )}

      {tab === "manual" && (
        <>
          {allowed && (
            <div className="lab-create">
              <section className="card form-panel wide lab-form">
                <h2>Nhập một lô</h2>
                <form className="form" onSubmit={handleSubmit}>
                  <label>
                    Lô hoặc mẻ
                    <select value={targetValue} onChange={(event) => chooseTarget(event.target.value)}>
                      <option value="">Chọn</option>
                      <optgroup label="Dầu quế">
                        {oilBatches.map((row) => (
                          <option key={row.id} value={`b:${row.id}`}>
                            {shortRef(row.batch_no)} · {row.material_name || row.material_code}
                          </option>
                        ))}
                      </optgroup>
                      <optgroup label="Thành phẩm">
                        {productBatches.map((row) => (
                          <option key={row.id} value={`b:${row.id}`}>
                            {shortRef(row.batch_no)} · {row.material_name || row.material_code}
                          </option>
                        ))}
                      </optgroup>
                      <optgroup label="Mẻ sản xuất">
                        {orders.map((row) => (
                          <option key={`o-${row.id}`} value={`o:${row.id}`}>
                            Mẻ {shortRef(row.order_no)}
                          </option>
                        ))}
                      </optgroup>
                    </select>
                  </label>
                  <div className="lab-metrics">
                    <label>
                      Chỉ số C14
                      <input
                        value={c14}
                        onChange={(event) => setC14(event.target.value)}
                        inputMode="decimal"
                        placeholder="13,5"
                      />
                      <span className="lab-rule">Đạt nếu từ 13,02 đến 14,39.</span>
                    </label>
                    <label>
                      Hàm lượng %
                      <input
                        value={tCa}
                        onChange={(event) => setTCa(event.target.value)}
                        inputMode="decimal"
                        placeholder="99,5"
                      />
                      <span className="lab-rule">Đạt nếu lớn hơn 99.</span>
                    </label>
                  </div>
                  <details className="lab-note">
                    <summary>Ghi chú, không bắt buộc</summary>
                    <textarea
                      value={gcData}
                      onChange={(event) => setGcData(event.target.value)}
                      rows={2}
                      placeholder="Ví dụ: pic chính 13,5"
                    />
                  </details>
                  <div className="form-actions">
                    <button type="submit">Lưu</button>
                  </div>
                  {entryError && <p className="lab-rule">{entryError}</p>}
                </form>
              </section>

              <aside className="lab-create__side">
                <section className={`card lab-verdict lab-verdict--${verdict.title === "Đạt" ? "ok" : verdict.title === "Không đạt" ? "bad" : "wait"}`}>
                  <span>Kết quả khi bấm Lưu</span>
                  <strong>{verdict.title}</strong>
                  <p>{verdict.detail}</p>
                </section>
              </aside>
            </div>
          )}

          <section className="card lab-results">
            <header className="lab-results__head">
              <h2>Kết quả kiểm nghiệm</h2>
              <Pagination
                page={resultPageSafe}
                pages={resultPages}
                total={tests.length}
                pageSize={resultPageSize}
                onPageChange={setResultPage}
                label="kết quả"
              />
            </header>
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Lô</th>
                    <th>Sản phẩm</th>
                    <th>Loại kiểm nghiệm</th>
                    <th>Chỉ số C14</th>
                    <th>Hàm lượng (%)</th>
                    <th>Kết quả</th>
                    <th>Thời gian</th>
                  </tr>
                </thead>
                <tbody>
                  {resultRows.map((t) => (
                    <tr key={String(t.id)}>
                      <td>{lotLabel(t)}</td>
                      <td>{productLabel(t)}</td>
                      <td>{nhan(LOAI_KIEM_NGHIEM, String(t.test_type))}</td>
                      <td>{t.c14 != null ? String(t.c14) : "—"}</td>
                      <td>{t.t_ca_percent != null ? String(t.t_ca_percent) : "—"}</td>
                      <td>
                        <StatusBadge status={String(t.result_status)} label={nhan(KET_QUA_CCP, String(t.result_status))} />
                      </td>
                      <td>{String(t.created_at).slice(0, 19)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <ul className="ops-card-list lab-result-cards">
              {resultRows.map((t) => (
                <li key={String(t.id)} className="ops-data-card">
                  <div className="ops-data-card__head">
                    <strong>{lotLabel(t)} · {productLabel(t)}</strong>
                    <StatusBadge status={String(t.result_status)} label={nhan(KET_QUA_CCP, String(t.result_status))} />
                  </div>
                  <dl className="ops-data-card__grid">
                    <div>
                      <dt>Loại</dt>
                      <dd>{nhan(LOAI_KIEM_NGHIEM, String(t.test_type))}</dd>
                    </div>
                    <div>
                      <dt>Chỉ số C14</dt>
                      <dd>{t.c14 != null ? String(t.c14) : "—"}</dd>
                    </div>
                    <div>
                      <dt>Hàm lượng (%)</dt>
                      <dd>{t.t_ca_percent != null ? String(t.t_ca_percent) : "—"}</dd>
                    </div>
                    <div>
                      <dt>Thời gian</dt>
                      <dd>{String(t.created_at).slice(0, 19)}</dd>
                    </div>
                  </dl>
                </li>
              ))}
            </ul>
          </section>
        </>
      )}

      {tab === "gc" && (
        <div className="lab-gc-grid">
          <section className="card">
            <h2 className="section-title">Đưa nhiều số từ file</h2>
            <p className="section-description">Mỗi dòng trong file là một lần đo của một lô.</p>
            <table className="table lab-example">
              <thead>
                <tr>
                  <th>Lô</th>
                  <th>Sản phẩm</th>
                  <th>Chỉ tiêu</th>
                  <th>Số</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>NVL-GC-001</td>
                  <td>Tinh dầu quế</td>
                  <td>C14</td>
                  <td>13,50</td>
                </tr>
                <tr>
                  <td>NVL-GC-001</td>
                  <td>Tinh dầu quế</td>
                  <td>Hàm lượng</td>
                  <td>99,70</td>
                </tr>
              </tbody>
            </table>
            <p className="lab-rule">File mẫu là 120 dòng của đúng lô này, để vẽ biểu đồ. Không phải danh sách nhiều sản phẩm.</p>
            <p>
              <a href="/samples/gc-giam-sat-mau.xlsx" download="gc-giam-sat-mau.xlsx">
                Tải file mẫu
              </a>
            </p>
            {canImport ? (
              <form className="form" onSubmit={handleGcImport}>
                <label>
                  Tệp CSV hoặc Excel
                  <input
                    type="file"
                    accept=".csv,.xlsx,text/csv,application/vnd.ms-excel,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    onChange={(event) => void handleFileChange(event.target.files?.[0] ?? null)}
                  />
                </label>
                <button type="submit" disabled={importing}>
                  {importing ? "Đang kiểm tra toàn bộ tệp…" : "Kiểm tra và import"}
                </button>
              </form>
            ) : (
              <AlertBanner tone="info" title="Không có quyền import">
                Chỉ tài khoản Lab hoặc Quản trị viên được nhập tệp; bạn vẫn có thể xem SPC.
              </AlertBanner>
            )}
            {preview.length > 0 && (
              <div className="gc-preview" aria-label="Xem trước tệp GC">
                <strong>
                  {gcFile?.name.toLowerCase().endsWith(".xlsx")
                    ? "Tệp đã chọn"
                    : `Xem trước ${Math.max(0, preview.length - 1)} dòng đầu`}
                </strong>
                <pre>{preview.join("\n")}</pre>
              </div>
            )}
          </section>

          <section className="card spc-panel">
            <div className="spc-panel__header">
              <div>
                <h2 className="section-title">Biểu đồ nhiều lần đo</h2>
                <p className="section-description">Điểm ngoài hai đường là quá trình lệch. Không đổi Đạt hay Không đạt của lô.</p>
              </div>
              <div className="spc-panel__filters">
                <label>
                  Chỉ tiêu
                  <select value={analyte} onChange={(event) => setAnalyte(event.target.value as "C14" | "tCA")}>
                    <option value="C14">Chỉ số dầu quế</option>
                    <option value="tCA">Hàm lượng %</option>
                  </select>
                </label>
                <label>
                  Trường hợp
                  <select value={spcCase} onChange={(event) => setSpcCase(event.target.value)}>
                    {SPC_CASES.map((item) => (
                      <option key={item.id || "all"} value={item.id}>
                        {item.label}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
            </div>
            {spcLoading ? (
              <p>Đang tải dữ liệu SPC…</p>
            ) : !spcView || spcView.status !== "ok" ? (
              <EmptyState
                title="Chưa đủ dữ liệu SPC"
                description={`Cần ít nhất 10 điểm. Hiện có ${spcView?.points.length ?? 0}.`}
                action={<button type="button" onClick={() => void loadSpc()}>Tải lại</button>}
              />
            ) : (
              <>
                <div className="spc-metrics">
                  <div><span>Trung bình</span><strong>{formatMetric(spcView.mean)}</strong></div>
                  <div><span>Giới hạn trên</span><strong>{formatMetric(spcView.ucl)}</strong></div>
                  <div><span>Giới hạn dưới</span><strong>{formatMetric(spcView.lcl)}</strong></div>
                </div>
                <SpcChart result={spcView} analyteCode={analyte} />
                <section className="spc-notes" aria-label="Nhận xét">
                  <div className="spc-conclusion">
                    {conclusions.map((item) => (
                      <AlertBanner key={item.title} tone={item.tone} title={item.title}>
                        {item.text}
                      </AlertBanner>
                    ))}
                  </div>
                </section>
              </>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
