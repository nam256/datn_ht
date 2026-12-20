import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  createRecallSimulation,
  downloadAuthenticated,
  downloadRecallCsv,
  getBatchPassport,
  getBatchQr,
  getLanOrigins,
  getTraceSuggestions,
  type LanInterface,
  traceBatch,
  type BatchPassport,
  type BatchTraceSuggest,
  type RecallAffectedBatch,
  type RecallSimulation,
  type User,
} from "../api";
import ActionBar from "../components/ui/ActionBar";
import AlertBanner from "../components/ui/AlertBanner";
import DataTable, { type DataTableColumn } from "../components/ui/DataTable";
import EmptyState from "../components/ui/EmptyState";
import FilterBar from "../components/ui/FilterBar";
import PageHeader from "../components/ui/PageHeader";
import StatusBadge from "../components/ui/StatusBadge";
import { HUONG_TRUY_XUAT, KET_QUA_CCP, LOAI_VAT_TU, TRANG_THAI_ME, nhan } from "../labels";

type TraceData = {
  batch_no: string;
  direction: string;
  input_batches: { batch_no: string; material_code: string; quantity: number; ccp_status?: string }[];
  production_orders: { order_no: string; status: string; planned_qty: number; actual_qty: number | null }[];
  output_batches: { batch_no: string; material_code: string; quantity: number; ccp_status?: string }[];
};

type Props = { user: User };

function displayDate(value: string | null) {
  return value ? new Date(value).toLocaleDateString("vi-VN") : "—";
}

function isLoopbackOrigin(origin: string) {
  try {
    const host = new URL(origin).hostname;
    return host === "localhost" || host === "127.0.0.1" || host === "[::1]";
  } catch {
    return true;
  }
}

function isIpv4Origin(origin: string) {
  try {
    return /^\d{1,3}(\.\d{1,3}){3}$/.test(new URL(origin).hostname);
  } catch {
    return false;
  }
}

const LAN_POLL_MS = 5000;

function pickPreferredQrBase(pageOrigin: string, lanOrigins: string[]) {
  const page = pageOrigin.replace(/\/$/, "");
  if (!isLoopbackOrigin(page)) return page;
  if (lanOrigins.length > 0) return lanOrigins[0].replace(/\/$/, "");
  return page;
}

const recallColumns: DataTableColumn<RecallAffectedBatch>[] = [
  { key: "level", header: "Tầng", render: (row) => row.depth },
  { key: "batch", header: "Lô ảnh hưởng", render: (row) => <strong>{row.batch_no}</strong> },
  { key: "material", header: "Vật tư", render: (row) => row.material || "—" },
  { key: "order", header: "Lệnh sản xuất", render: (row) => row.order_no ?? "Lô nguồn" },
  { key: "quantity", header: "Số lượng", render: (row) => `${row.quantity} kg` },
  {
    key: "quality",
    header: "Trạng thái chất lượng",
    render: (row) => <StatusBadge status={row.quality_status} />,
  },
];

export default function Trace({ user }: Props) {
  const [batchNo, setBatchNo] = useState("");
  const [suggestions, setSuggestions] = useState<BatchTraceSuggest[]>([]);
  const [data, setData] = useState<TraceData | null>(null);
  const [passport, setPassport] = useState<BatchPassport | null>(null);
  const [qrUrl, setQrUrl] = useState("");
  const [qrTarget, setQrTarget] = useState("");
  const [qrBase, setQrBase] = useState(() => window.location.origin.replace(/\/$/, ""));
  const [lanOrigins, setLanOrigins] = useState<string[]>([]);
  const [lanIfaces, setLanIfaces] = useState<LanInterface[]>([]);
  const [qrBusy, setQrBusy] = useState(false);
  const [qrExpiresHours, setQrExpiresHours] = useState(4);
  const [reason, setReason] = useState("");
  const [recall, setRecall] = useState<RecallSimulation | null>(null);
  const [err, setErr] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const [recallLoading, setRecallLoading] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const canRecall = ["attp", "ql_nm", "admin"].includes(user.role);

  const [searchParams] = useSearchParams();
  const requestedBatch = searchParams.get("batch") ?? "";
  const urlParams = new URLSearchParams(window.location.search);
  const scanQrToken = urlParams.get("qt");
  const scanMode =
    urlParams.get("view") === "scan" ||
    (Boolean(urlParams.get("batch")) && window.matchMedia("(max-width: 720px)").matches);
  const qrTokenInvalid = scanMode && Boolean(scanQrToken) && passport?.qr_token_valid === false;
  const qrTokenMissing = scanMode && !scanQrToken;

  // Dùng ref để refreshLanOrigins ổn định (không đổi identity mỗi lần setState → tránh vòng lặp gọi API vô hạn).
  const qrBaseRef = useRef(qrBase);
  const lanOriginsRef = useRef<string[]>([]);
  const qrGeneratedBaseRef = useRef("");
  const batchRef = useRef<string | null>(null);
  qrBaseRef.current = qrBase;
  lanOriginsRef.current = lanOrigins;
  batchRef.current = passport?.batch_no ?? null;

  const refreshLanOrigins = useCallback(async (options?: { forcePick?: boolean; currentBase?: string }) => {
    const currentBase = (options?.currentBase ?? qrBaseRef.current).replace(/\/$/, "");
    try {
      const result = await getLanOrigins();
      const origins = result.origins.map((item) => item.replace(/\/$/, ""));
      setLanOrigins((prev) => (prev.join("|") === origins.join("|") ? prev : origins));
      const ifaces = (result.interfaces ?? []).map((item) => ({
        ...item,
        origin: item.origin.replace(/\/$/, ""),
      }));
      setLanIfaces((prev) => (JSON.stringify(prev) === JSON.stringify(ifaces) ? prev : ifaces));
      const force = Boolean(options?.forcePick);
      if (force || !currentBase || isLoopbackOrigin(currentBase) || !origins.includes(currentBase)) {
        const next = pickPreferredQrBase(window.location.origin, origins);
        setQrBase(next);
        return { origins, base: next };
      }
      return { origins, base: currentBase };
    } catch {
      return { origins: lanOriginsRef.current, base: currentBase || window.location.origin.replace(/\/$/, "") };
    }
  }, []);

  const regenerateQr = useCallback(async (batch: string, base: string) => {
    const trimmed = batch.trim();
    const origin = base.replace(/\/$/, "");
    if (!trimmed || !origin) return;
    setQrBusy(true);
    try {
      const { blob, targetUrl, expiresHours } = await getBatchQr(trimmed, origin);
      setQrUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return URL.createObjectURL(blob);
      });
      setQrTarget(targetUrl);
      setQrExpiresHours(expiresHours);
      qrGeneratedBaseRef.current = origin;
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tạo mã QR.");
    } finally {
      setQrBusy(false);
    }
  }, []);

  useEffect(() => {
    getTraceSuggestions()
      .then(setSuggestions)
      .catch((error) => setErr(error instanceof Error ? error.message : "Không thể tải gợi ý mã lô."));
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      getTraceSuggestions(batchNo)
        .then(setSuggestions)
        .catch((error) => setErr(error instanceof Error ? error.message : "Không thể lọc mã lô."));
    }, 250);
    return () => window.clearTimeout(timer);
  }, [batchNo]);

  useEffect(() => () => {
    if (qrUrl) URL.revokeObjectURL(qrUrl);
  }, [qrUrl]);

  // Đổi Wi‑Fi / online lại → lấy IP LAN mới và làm mới QR
  useEffect(() => {
    async function onOnline() {
      const { base } = await refreshLanOrigins({ forcePick: true });
      if (passport?.batch_no) {
        await regenerateQr(passport.batch_no, base);
        setSuccess("Phát hiện đổi mạng — đã cập nhật QR theo IP mới.");
      }
    }
    async function onFocus() {
      const { origins, base } = await refreshLanOrigins({ forcePick: false });
      if (passport?.batch_no && origins.length > 0 && !origins.includes(qrGeneratedBaseRef.current) && base !== qrGeneratedBaseRef.current) {
        await regenerateQr(passport.batch_no, base);
        setSuccess("IP mạng đã đổi — đã cập nhật QR.");
      }
    }
    window.addEventListener("online", onOnline);
    window.addEventListener("focus", onFocus);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("focus", onFocus);
    };
  }, [passport?.batch_no, refreshLanOrigins, regenerateQr]);

  // Tự dò IP LAN định kỳ: đổi Wi‑Fi trình duyệt không phải lúc nào cũng bắn "online",
  // nên không thể chỉ chờ sự kiện. IP trong QR không còn thuộc card nào đang chạy → tự đổi + tạo lại QR.
  useEffect(() => {
    if (scanMode) return;
    let stopped = false;
    async function poll() {
      if (stopped || document.hidden) return;
      try {
        const result = await getLanOrigins();
        if (stopped) return;
        const origins = result.origins.map((item) => item.replace(/\/$/, ""));
        const ifaces = (result.interfaces ?? []).map((item) => ({ ...item, origin: item.origin.replace(/\/$/, "") }));
        setLanOrigins((prev) => (prev.join("|") === origins.join("|") ? prev : origins));
        setLanIfaces((prev) =>
          JSON.stringify(prev) === JSON.stringify(ifaces) ? prev : ifaces,
        );
        const current = qrGeneratedBaseRef.current || qrBaseRef.current;
        // Chỉ thay khi QR đang dùng IP số không còn tồn tại (hoặc loopback); tên miền thì giữ nguyên.
        const stale =
          origins.length > 0 &&
          !origins.includes(current) &&
          (isLoopbackOrigin(current) || isIpv4Origin(current));
        if (!stale) return;
        const next = origins[0];
        setQrBase(next);
        qrBaseRef.current = next;
        const batch = batchRef.current;
        if (!batch) {
          qrGeneratedBaseRef.current = "";
        } else {
          await regenerateQr(batch, next);
          setSuccess("Phát hiện đổi mạng — đã tự cập nhật IP và QR.");
        }
      } catch {
        // Mất mạng tạm thời: bỏ qua, lần dò sau sẽ thử lại.
      }
    }
    const timer = window.setInterval(() => void poll(), LAN_POLL_MS);
    window.addEventListener("online", poll);
    const conn = (navigator as Navigator & { connection?: EventTarget }).connection;
    conn?.addEventListener("change", poll);
    return () => {
      stopped = true;
      window.clearInterval(timer);
      window.removeEventListener("online", poll);
      conn?.removeEventListener("change", poll);
    };
  }, [scanMode, regenerateQr]);

  useEffect(() => {
    void refreshLanOrigins({ forcePick: true });
  }, [refreshLanOrigins]);

  useEffect(() => {
    if (requestedBatch) void runSearch(requestedBatch);
    // Đọc lại mã lô khi bấm cảnh báo, kể cả khi trang truy xuất đang mở.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requestedBatch]);

  useEffect(() => {
    if (!passport || passport.batch_no !== requestedBatch) return;
    document.getElementById("lot-focus")?.scrollIntoView({ block: "start" });
  }, [passport, requestedBatch]);

  async function runSearch(code: string) {
    const trimmed = code.trim();
    if (!trimmed) return;
    setBatchNo(trimmed);
    setErr("");
    setSuccess("");
    setData(null);
    setPassport(null);
    setRecall(null);
    setQrTarget("");
    setLoading(true);
    try {
      const { base } = await refreshLanOrigins({ currentBase: qrBase });
      const incoming = new URLSearchParams(window.location.search);
      const keepScan = incoming.get("view") === "scan";
      const keepQt = incoming.get("qt");
      const tracePath = keepScan
        ? `/trace?batch=${encodeURIComponent(trimmed)}&view=scan${keepQt ? `&qt=${encodeURIComponent(keepQt)}` : ""}`
        : `/trace?batch=${encodeURIComponent(trimmed)}`;
      const [traceResult, passportResult] = await Promise.all([
        traceBatch(trimmed),
        getBatchPassport(trimmed, keepScan ? keepQt : null),
      ]);
      setData(traceResult);
      setPassport(passportResult);
      // Điện thoại quét QR: ưu tiên hộ chiếu, chưa cần tạo lại QR ngay
      if (!keepScan && !window.matchMedia("(max-width: 720px)").matches) {
        await regenerateQr(trimmed, base);
      }
      window.history.replaceState(null, "", tracePath);
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tải hồ sơ lô.");
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    await runSearch(batchNo);
  }

  async function handleRecall(e: React.FormEvent) {
    e.preventDefault();
    if (!passport || !reason.trim()) {
      setErr("Vui lòng nhập lý do mô phỏng thu hồi.");
      return;
    }
    setErr("");
    setSuccess("");
    setRecallLoading(true);
    try {
      const result = await createRecallSimulation(passport.batch_no, reason.trim());
      setRecall(result);
      setSuccess(`Đã mô phỏng ${result.affected_batches.length} lô ảnh hưởng trong ${result.duration_ms} ms.`);
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể chạy mô phỏng thu hồi.");
    } finally {
      setRecallLoading(false);
    }
  }

  async function handleCsvDownload() {
    if (!recall) return;
    setErr("");
    try {
      await downloadRecallCsv(recall.id);
    } catch (error) {
      setErr(error instanceof Error ? error.message : "Không thể tải CSV.");
    }
  }

  async function handleCertificateDownload() {
    if (!passport?.certificate_url) return;
    if (scanMode && passport.qr_token_valid === false) {
      setErr("Mã QR đã hết hạn hoặc không hợp lệ — không tải được chứng nhận. Nhờ bộ phận tạo QR mới.");
      return;
    }
    setErr("");
    setSuccess("");
    try {
      const how = await downloadAuthenticated(
        passport.certificate_url.replace("/api/v1", ""),
        `chung-nhan-giai-phong-${passport.batch_no}.pdf`,
      );
      if (how === "shared") {
        setSuccess("Đã mở chia sẻ — chọn Lưu vào Files / Tải xuống để giữ file PDF.");
      } else if (how === "opened") {
        setSuccess("Đã mở PDF trên tab mới — dùng nút chia sẻ của trình duyệt để lưu file.");
      } else {
        setSuccess("Đã tải chứng nhận giải phóng.");
      }
    } catch (error) {
      if (error instanceof DOMException && error.name === "AbortError") {
        setErr("Đã hủy chia sẻ — bấm lại Tải chứng nhận nếu cần lưu file.");
        return;
      }
      setErr(error instanceof Error ? error.message : "Không thể tải chứng nhận.");
    }
  }

  return (
    <div className={`page-shell trace-page${scanMode ? " trace-page--scan" : ""}`}>
      <PageHeader
        title={scanMode ? "Hộ chiếu số" : "Hộ chiếu lô & mô phỏng thu hồi"}
        description={
          scanMode
            ? "Quét QR trên điện thoại — xem thông tin lô và tải chứng nhận."
            : "Truy xuất nguồn gốc, tạo QR cho điện thoại và mô phỏng thu hồi."
        }
      />

      {!scanMode && (
        <form className="trace-search-form" onSubmit={handleSearch}>
          <FilterBar ariaLabel="Tra cứu hộ chiếu lô">
            <label className="trace-search-field">
              Mã lô hàng
              <input
                value={batchNo}
                onChange={(e) => setBatchNo(e.target.value)}
                list="trace-batch-suggestions"
                placeholder="Gõ hoặc chọn mã lô, ví dụ NVL-20260624-001"
                autoComplete="off"
              />
              <datalist id="trace-batch-suggestions">
                {suggestions.map((s) => (
                  <option key={s.batch_no} value={s.batch_no}>
                    {s.material_code} — {s.trace_hint}
                  </option>
                ))}
              </datalist>
            </label>
            <button type="submit" className="trace-search-submit" disabled={loading}>
              {loading ? "Đang tra cứu…" : "Tra cứu"}
            </button>
          </FilterBar>
        </form>
      )}

      {!scanMode && suggestions.length > 0 && (
        <div className="card">
          <h3 style={{ marginTop: 0, fontSize: "1rem" }}>Gợi ý mã lô — bấm để tra cứu nhanh</h3>
          <p style={{ fontSize: "0.875rem", color: "#64748b", margin: "0 0 0.75rem" }}>
            Liệt kê các lô gần đây (nguyên liệu và thành phẩm). Gõ vào ô trên để lọc theo mã lô hoặc tên vật tư.
          </p>
          <div className="trace-chips">
            {suggestions.map((s) => (
              <button
                key={s.batch_no}
                type="button"
                className={`trace-chip${batchNo === s.batch_no ? " active" : ""}`}
                onClick={() => runSearch(s.batch_no)}
                title={s.trace_hint}
              >
                <strong>{s.batch_no}</strong>
                <span>
                  {s.material_code} · {nhan(LOAI_VAT_TU, s.material_type)}
                  {s.quantity > 0 ? ` · ${s.quantity} kg` : ""}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}

      {err && <AlertBanner tone="danger" title="Không thể hoàn tất" onClose={() => setErr("")}>{err}</AlertBanner>}
      {success && <AlertBanner tone="success" onClose={() => setSuccess("")}>{success}</AlertBanner>}
      {qrTokenInvalid && (
        <AlertBanner tone="warning" title="Mã QR không còn hiệu lực">
          Token QR hết hạn (thường sau vài giờ) hoặc không khớp lô. Người lạ quét trộm cũng không tải được chứng nhận.
          Tra cứu lại trên máy tính và bấm <strong>Làm mới IP + QR</strong>.
        </AlertBanner>
      )}
      {qrTokenMissing && (
        <AlertBanner tone="info" title="Thiếu token QR">
          Link không có mã bảo vệ — chỉ xem thông tin cơ bản; hãy dùng QR mới từ hệ thống để tải chứng nhận an toàn hơn.
        </AlertBanner>
      )}
      {!loading && !data && !scanMode && (
        <EmptyState title="Chưa chọn lô" description="Nhập hoặc chọn một mã lô để xem hộ chiếu số." />
      )}
      {loading && scanMode && <p className="loading-state">Đang mở hộ chiếu lô…</p>}

      {passport && (
        <>
          <div className="ops-summary" id="lot-focus">
            <div className="ops-summary__item">
              <span>Mã lô</span>
              <strong>{passport.batch_no}</strong>
            </div>
            <div className="ops-summary__item">
              <span>Chất lượng</span>
              <strong>
                <StatusBadge status={passport.quality_status} />
              </strong>
            </div>
            <div className="ops-summary__item">
              <span>Số lượng</span>
              <strong>{passport.quantity.toLocaleString("vi-VN")} kg</strong>
            </div>
          </div>

          <div className={`grid trace-passport-grid${scanMode ? " trace-passport-grid--scan" : ""}`}>
            <section className="card trace-passport">
              <header className="ops-form-head">
                <div>
                  <h2>Hộ chiếu lô {passport.batch_no}</h2>
                  <p>{scanMode ? "Thông tin chính để kiểm tra trên điện thoại." : "Nguồn gốc, chất lượng và điểm kiểm soát của lô."}</p>
                </div>
                <div className="status-list">
                  <StatusBadge status={passport.quality_status} />
                  <StatusBadge status={passport.ccp_status} />
                </div>
              </header>
              <dl className="ops-data-card__grid trace-passport__grid">
                <div className="full">
                  <dt>Vật tư</dt>
                  <dd>
                    <strong>{passport.material_name}</strong> — {passport.material_code}
                  </dd>
                </div>
                <div>
                  <dt>Nhà cung cấp</dt>
                  <dd>{passport.supplier_name ?? "Nội bộ sản xuất"}</dd>
                </div>
                <div>
                  <dt>Ngày nhập/sản xuất</dt>
                  <dd>{displayDate(passport.mfg_date ?? passport.received_at)}</dd>
                </div>
                <div>
                  <dt>Hạn dùng</dt>
                  <dd>{displayDate(passport.expiry_date)}</dd>
                </div>
                <div>
                  <dt>Số lượng</dt>
                  <dd>{passport.quantity.toLocaleString("vi-VN")} kg</dd>
                </div>
                <div className="full">
                  <dt>Lệnh nguồn</dt>
                  <dd>
                    {passport.source_order
                      ? `${passport.source_order.order_no} (${nhan(TRANG_THAI_ME, passport.source_order.status)})`
                      : "Không có"}
                  </dd>
                </div>
              </dl>
              {!scanMode && passport.certificate_url && (
                <ActionBar align="start">
                  <button type="button" className="secondary" onClick={handleCertificateDownload}>
                    Tải chứng nhận giải phóng
                  </button>
                </ActionBar>
              )}
              {scanMode && !passport.certificate_url && (
                <AlertBanner tone="info">Lô chưa có chứng nhận giải phóng để tải.</AlertBanner>
              )}
            </section>
            {!scanMode && (
            <section className="card trace-qr">
              <header className="ops-form-head">
                <div>
                  <h2>QR hộ chiếu số</h2>
                  <p>Chọn địa chỉ mạng rồi quét trên điện thoại — mở hộ chiếu và tải chứng nhận nhanh.</p>
                </div>
              </header>
              <label className="trace-qr__base">
                Địa chỉ nhúng trong QR (điện thoại phải cùng mạng)
                <select
                  value={qrBase}
                  onChange={(event) => {
                    const next = event.target.value.replace(/\/$/, "");
                    setQrBase(next);
                    void regenerateQr(passport.batch_no, next);
                  }}
                >
                  {!isLoopbackOrigin(window.location.origin) ? (
                    <option value={window.location.origin.replace(/\/$/, "")}>
                      Trang hiện tại — {window.location.origin}
                    </option>
                  ) : null}
                  {(lanIfaces.length > 0
                    ? lanIfaces
                    : lanOrigins.map((origin) => ({
                        name: "LAN",
                        ip: "",
                        origin,
                        virtual: false,
                        active: false,
                      }))
                  ).map((iface) => (
                    <option key={iface.origin} value={iface.origin}>
                      {iface.name || "LAN"}
                      {iface.active ? " (mạng đang dùng)" : ""} — {iface.origin}
                    </option>
                  ))}
                  {isLoopbackOrigin(window.location.origin) ? (
                    <option value={window.location.origin.replace(/\/$/, "")}>
                      Chỉ máy này (không quét được bằng điện thoại) — {window.location.origin}
                    </option>
                  ) : null}
                </select>
              </label>
              <ActionBar align="start">
                <button
                  type="button"
                  className="secondary"
                  disabled={qrBusy}
                  onClick={() => {
                    void (async () => {
                      const { base } = await refreshLanOrigins({ forcePick: true });
                      await regenerateQr(passport.batch_no, base);
                      setSuccess("Đã làm mới IP mạng và mã QR.");
                    })();
                  }}
                >
                  {qrBusy ? "Đang tạo QR…" : "Làm mới IP + QR"}
                </button>
              </ActionBar>
              {qrUrl && <img src={qrUrl} alt={`QR truy xuất lô ${passport.batch_no}`} width="220" height="220" />}
              <p className="section-description">
                Quét để mở:{" "}
                {qrTarget ? (
                  <a href={qrTarget} target="_blank" rel="noreferrer">
                    {qrTarget}
                  </a>
                ) : (
                  "Chưa tạo QR"
                )}
              </p>
              <p className="section-description">
                Điện thoại quét → đăng nhập → xem hộ chiếu → bấm <strong>Tải chứng nhận</strong>.
                Điện thoại phải cùng Wi‑Fi với máy tính. 4G/5G không mở được trang này.
                Nếu máy tính đang nối vào điểm phát của điện thoại, bấm <strong>Làm mới IP + QR</strong> rồi
                quét bằng một điện thoại khác — chính máy đang phát sóng thường không vào được máy tính.
                QR hết hạn sau <strong>{qrExpiresHours} giờ</strong>. Đổi mạng thì bấm <strong>Làm mới IP + QR</strong>.
              </p>
            </section>
            )}
          </div>

          {scanMode && (
            <>
              <div className="trace-scan-actions">
                <button
                  type="button"
                  className="trace-scan-actions__primary"
                  disabled={!passport.certificate_url || passport.qr_token_valid === false}
                  onClick={() => void handleCertificateDownload()}
                >
                  {passport.qr_token_valid === false
                    ? "QR hết hạn — không tải được"
                    : passport.certificate_url
                      ? "Tải chứng nhận giải phóng"
                      : "Chưa có chứng nhận"}
                </button>
                <button
                  type="button"
                  className="secondary trace-scan-actions__secondary"
                  onClick={() => setShowAdvanced((open) => !open)}
                >
                  {showAdvanced ? "Ẩn truy xuất / thu hồi" : "Xem truy xuất & thu hồi"}
                </button>
              </div>
            </>
          )}
        </>
      )}

      {data && (!scanMode || showAdvanced) && (
        <div className="grid trace-lineage">
          <section className="card">
            <header className="ops-form-head">
              <div>
                <h3>Lô: {data.batch_no}</h3>
                <p>Loại lô: {nhan(HUONG_TRUY_XUAT, data.direction)}</p>
              </div>
            </header>
            <h4 className="trace-lineage__subhead">Mẻ sản xuất liên quan</h4>
            {data.production_orders.length > 0 ? (
              <ul className="ops-card-list">
                {data.production_orders.map((o) => (
                  <li key={o.order_no} className="ops-mini-card">
                    <strong>{o.order_no}</strong>
                    <span>
                      {nhan(TRANG_THAI_ME, o.status)} · Kế hoạch {o.planned_qty} kg
                      {o.actual_qty != null ? ` · Thực tế ${o.actual_qty} kg` : ""}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="section-description">Không có mẻ sản xuất liên quan.</p>
            )}
          </section>
          <section className="card">
            <header className="ops-form-head">
              <div>
                <h4>Nguyên liệu đầu vào</h4>
                <p>Các lô nguyên liệu đã dùng để tạo ra lô này.</p>
              </div>
            </header>
            {data.input_batches.length > 0 ? (
              <ul className="ops-card-list">
                {data.input_batches.map((b) => (
                  <li key={b.batch_no} className="ops-mini-card">
                    <strong>{b.batch_no}</strong>
                    <span>
                      {b.material_code} · {b.quantity} kg · Điểm kiểm soát:{" "}
                      {b.ccp_status ? nhan(KET_QUA_CCP, b.ccp_status) : "—"}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="section-description">Không có.</p>
            )}
          </section>
          <section className="card">
            <header className="ops-form-head">
              <div>
                <h4>
                  Thành phẩm đầu ra
                  {data.direction === "TP" && data.output_batches.some((b) => b.batch_no === data.batch_no) && (
                    <span className="trace-lineage__hint"> (lô đang tra cứu)</span>
                  )}
                </h4>
                <p>Lô thành phẩm được tạo ra từ lô này, nếu có.</p>
              </div>
            </header>
            {data.output_batches.length > 0 ? (
              <ul className="ops-card-list">
                {data.output_batches.map((b) => (
                  <li key={b.batch_no} className="ops-mini-card">
                    <strong>{b.batch_no}</strong>
                    <span>
                      {b.material_code} · {b.quantity} kg
                      {b.batch_no === data.batch_no ? " · đầu ra mẻ sản xuất" : ""}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="section-description">Không có — lô này chưa được dùng làm NVL cho mẻ SX khác.</p>
            )}
            {data.direction === "NVL" && !data.output_batches.length && (
              <p className="section-description">
                Tra cứu lô thành phẩm (TP-…) sau khi hoàn thành mẻ sản xuất để xem chuỗi đầy đủ.
              </p>
            )}
          </section>
        </div>
      )}

      {passport && canRecall && (!scanMode || showAdvanced) && (
        <section className="card trace-recall">
          <header className="ops-form-head">
            <div>
              <h2>Mô phỏng thu hồi</h2>
              <p>Xác định toàn bộ lô và lệnh sản xuất downstream bị ảnh hưởng nếu thu hồi lô này.</p>
            </div>
          </header>
          <form onSubmit={handleRecall}>
            <FilterBar ariaLabel="Thông tin mô phỏng thu hồi">
              <label>
                Lý do mô phỏng
                <input
                  value={reason}
                  onChange={(event) => setReason(event.target.value)}
                  placeholder="Ví dụ: nghi ngờ nguyên liệu không phù hợp"
                  required
                />
              </label>
              <button type="submit" disabled={recallLoading}>
                {recallLoading ? "Đang duyệt chuỗi…" : "Chạy mô phỏng"}
              </button>
            </FilterBar>
          </form>
          {recall ? (
            <>
              <ActionBar align="between">
                <p>
                  <strong>{recall.affected_batches.length}</strong> lô,{" "}
                  <strong>{recall.affected_orders.length}</strong> lệnh sản xuất — {recall.duration_ms} ms
                </p>
                <button type="button" className="secondary" onClick={handleCsvDownload}>Tải CSV</button>
              </ActionBar>
              <DataTable
                caption="Các lô bị ảnh hưởng trong mô phỏng"
                columns={recallColumns}
                rows={recall.affected_batches}
                rowKey={(row) => row.batch_id}
              />
              <ul className="ops-card-list trace-cards">
                {recall.affected_batches.map((row) => (
                  <li key={row.batch_id} className="ops-data-card">
                    <div className="ops-data-card__head">
                      <strong>{row.batch_no}</strong>
                      <StatusBadge status={row.quality_status} />
                    </div>
                    <dl className="ops-data-card__grid">
                      <div>
                        <dt>Tầng</dt>
                        <dd>{row.depth}</dd>
                      </div>
                      <div>
                        <dt>Vật tư</dt>
                        <dd>{row.material || "—"}</dd>
                      </div>
                      <div>
                        <dt>Lệnh sản xuất</dt>
                        <dd>{row.order_no ?? "Lô nguồn"}</dd>
                      </div>
                      <div>
                        <dt>Số lượng</dt>
                        <dd>{row.quantity} kg</dd>
                      </div>
                    </dl>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <EmptyState
              title="Chưa có kết quả mô phỏng"
              description="Mô phỏng chỉ đọc, không thay đổi tồn kho hoặc trạng thái chất lượng."
            />
          )}
        </section>
      )}
      {passport && !canRecall && (!scanMode || showAdvanced) && (
        <AlertBanner tone="info">
          Vai trò ATTP, quản lý nhà máy hoặc quản trị viên mới được chạy mô phỏng thu hồi.
        </AlertBanner>
      )}
    </div>
  );
}
