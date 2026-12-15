import { useCallback, useEffect, useMemo, useState } from "react";
import {
  addOperation,
  approveProductionOrder,
  cancelProductionOrder,
  completeProductionOrder,
  createProductionOrder,
  getMaterials,
  getOrderOperations,
  getProductionOrders,
  getProductionReservations,
  startProductionOrder,
  type MaterialReservation,
  type User,
} from "../api";
import ActionBar from "../components/ui/ActionBar";
import AlertBanner from "../components/ui/AlertBanner";
import EmptyState from "../components/ui/EmptyState";
import PageHeader from "../components/ui/PageHeader";
import StatusBadge from "../components/ui/StatusBadge";
import { useLiveReload } from "../liveReload";
import { canWrite, roleHint } from "../roles";
import { shortRef, sortByRef } from "../shortRef";

type Order = {
  id: number;
  order_no: string;
  product_code: string;
  planned_qty: number;
  status: string;
  order_type: string;
  output_batch_no: string | null;
};

type OperationRow = { ccp2_status?: string };

type Scope = "active" | "cancelled" | "all";

function kg(value: number): string {
  return value.toLocaleString("vi-VN", { maximumFractionDigits: 3 });
}

function YieldDemo() {
  return (
    <div className="production-yield">
      <p>
        <strong>Ví dụ demo, đầu vào 100 kg.</strong> Số này là kg đã xuất, không phải kg thành phẩm sẽ sinh.
        Lô tạo ra bằng đúng sản lượng ghi lúc hoàn thành, và số ghi không được lớn hơn 100 kg.
      </p>
      <ul>
        <li>Ghi 72 kg và chọn đủ đóng thành phẩm → kho nhận 72 kg TP-TCA. Hao 28 kg không vào kho.</li>
        <li>Ghi 72 kg và chọn giữ thành phẩm thô → kho nhận 72 kg BTP-THO. Không tạo thêm TP-TCA.</li>
        <li>Ghi 120 kg là sai: lớn hơn nguyên liệu đã xuất, mẻ không được hoàn thành.</li>
      </ul>
    </div>
  );
}

type Props = { user: User };

export default function Production({ user }: Props) {
  const [orders, setOrders] = useState<Order[]>([]);
  const [materials, setMaterials] = useState<{ id: number; code: string; name: string; type: string }[]>([]);
  const [reservations, setReservations] = useState<Record<number, MaterialReservation[]>>({});
  const [scope, setScope] = useState<Scope>("active");
  const [productId, setProductId] = useState("");
  const [orderType, setOrderType] = useState<"normal" | "redistill">("normal");
  const [plannedQty, setPlannedQty] = useState("100");
  const [finishAs, setFinishAs] = useState<Record<number, "tp" | "btp">>({});
  const [operations, setOperations] = useState<Record<number, OperationRow[]>>({});
  const [tTop, setTTop] = useState("108");
  const [tCa, setTCa] = useState("99.5");
  const [actualQty, setActualQty] = useState("80");
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const canProd = canWrite(user, "production");
  const canApprove = canWrite(user, "production-approve");

  const reload = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [orderRows, materialRows] = await Promise.all([getProductionOrders(), getMaterials()]);
      const running = (orderRows as Order[]).filter((order) => order.status === "running");
      const [reservationRows, operationRows] = await Promise.all([
        Promise.all(
          (orderRows as Order[]).map(async (order) => [order.id, await getProductionReservations(order.id)] as const),
        ),
        Promise.all(running.map(async (order) => [order.id, await getOrderOperations(order.id)] as const)),
      ]);
      setOrders(sortByRef(orderRows, (row: Order) => row.order_no, (row: Order) => row.id));
      setOperations(Object.fromEntries(operationRows));
      setMaterials(materialRows.filter((item: { type: string }) => item.type === "TP"));
      setReservations(Object.fromEntries(reservationRows));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể tải dữ liệu sản xuất.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);
  useLiveReload(["/production"], () => void reload());

  const visibleOrders = useMemo(() => {
    if (scope === "cancelled") return orders.filter((order) => order.status === "cancelled");
    if (scope === "all") return orders;
    return orders.filter((order) => order.status !== "cancelled");
  }, [orders, scope]);

  const summary = useMemo(() => {
    const cancelled = orders.filter((order) => order.status === "cancelled").length;
    const done = orders.filter((order) => order.status === "done").length;
    const running = orders.filter((order) => order.status !== "cancelled" && order.status !== "done").length;
    return { total: orders.length, running, cancelled, done };
  }, [orders]);

  async function runAction(action: () => Promise<unknown>, message: string) {
    setBusy(true);
    setError(null);
    setSuccess(null);
    try {
      await action();
      await reload();
      setSuccess(message);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Không thể thực hiện thao tác.");
    } finally {
      setBusy(false);
    }
  }

  async function handleCreate(event: React.FormEvent) {
    event.preventDefault();
    await runAction(
      () =>
        createProductionOrder({
          product_material_id: Number(productId),
          planned_qty: Number(plannedQty),
          order_type: orderType,
        }),
      "Đã tạo mẻ sản xuất.",
    );
  }

  return (
    <div className="page-shell production-page">
      <PageHeader
        title="Quản lý sản xuất"
        description="Khi duyệt mẻ, hệ thống tự giữ chỗ nguyên liệu theo hạn dùng sớm nhất; khi bắt đầu mẻ sẽ xuất đúng các lô đã giữ chỗ."
      />

      <div className="ops-summary">
        <div className="ops-summary__item">
          <span>Tổng mẻ</span>
          <strong>{summary.total}</strong>
        </div>
        <div className="ops-summary__item">
          <span>Đang xử lý</span>
          <strong>{summary.running}</strong>
        </div>
        <div className={`ops-summary__item${summary.cancelled > 0 ? " ops-summary__item--warn" : ""}`}>
          <span>Đã hủy</span>
          <strong>{summary.cancelled}</strong>
        </div>
        <div className="ops-summary__item">
          <span>Hoàn thành</span>
          <strong>{summary.done}</strong>
        </div>
      </div>

      {!canProd && <AlertBanner tone="warning">{roleHint("production")}</AlertBanner>}
      {error && (
        <AlertBanner tone="danger" title="Không thể xử lý" onClose={() => setError(null)}>
          {error}
        </AlertBanner>
      )}
      {success && (
        <AlertBanner tone="success" title="Thành công" onClose={() => setSuccess(null)}>
          {success}
        </AlertBanner>
      )}

      {canProd && (
        <section className="card production-create">
          <header className="ops-form-head">
            <div>
              <h2>Tạo mẻ sản xuất mới</h2>
              <p>
                Mẻ thường lấy dầu quế đã giải phóng. Mẻ chưng cất lại lấy thành phẩm thô đã giải phóng. Cả hai đều hướng tới TP-TCA.
              </p>
            </div>
          </header>

          <ol className="production-flow production-flow--row" aria-label="Quy trình mẻ sản xuất">
            <li>
              <strong>1. Tạo mẻ</strong>
              <span>Bản nháp kế hoạch</span>
            </li>
            <li>
              <strong>2. Duyệt & giữ chỗ</strong>
              <span>Hạn dùng sớm nhất</span>
            </li>
            <li>
              <strong>3. Bắt đầu SX</strong>
              <span>Xuất nguyên liệu</span>
            </li>
            <li>
              <strong>4. Điểm KS 2</strong>
              <span>Nhiệt độ & thành phần</span>
            </li>
            <li>
              <strong>5. Hoàn thành</strong>
              <span>Sản lượng thực tế</span>
            </li>
          </ol>

          <form className="form production-create__form" onSubmit={handleCreate}>
            <div className="form-grid production-create__grid">
              <label className="full">
                Loại mẻ
                <select value={orderType} onChange={(event) => setOrderType(event.target.value as "normal" | "redistill")}>
                  <option value="normal">Mẻ thường — dầu quế</option>
                  <option value="redistill">Chưng cất lại — thành phẩm thô</option>
                </select>
              </label>
              <label className="full">
                Sản phẩm
                <select value={productId} onChange={(event) => setProductId(event.target.value)} required>
                  <option value="">— Chọn sản phẩm —</option>
                  {materials.map((material) => (
                    <option key={material.id} value={material.id}>
                      {material.code} — {material.name}
                    </option>
                  ))}
                </select>
              </label>
              <label className="full">
                Số lượng kế hoạch (kg)
                <input
                  value={plannedQty}
                  onChange={(event) => setPlannedQty(event.target.value)}
                  type="number"
                  inputMode="decimal"
                  step="0.1"
                  min="0.1"
                  required
                />
              </label>
              <div className="full production-create__actions">
                <p className="production-create__hint">
                  {orderType === "redistill"
                    ? "Kế hoạch là kg BTP-THO sẽ giữ chỗ, chưa phải kg TP-TCA. Thành phẩm chỉ bằng số ghi lúc hoàn thành."
                    : "Kế hoạch là kg NVL-QUE sẽ giữ chỗ, chưa phải kg TP-TCA. Thành phẩm chỉ bằng số ghi lúc hoàn thành."}
                </p>
                <YieldDemo />
                <button type="submit" disabled={busy || !productId}>
                  {busy ? "Đang tạo…" : "Tạo mẻ sản xuất"}
                </button>
              </div>
            </div>
          </form>
        </section>
      )}

      <div className="page-tabs" role="tablist" aria-label="Lọc mẻ sản xuất">
        <button
          type="button"
          role="tab"
          className={scope === "active" ? "active" : undefined}
          aria-selected={scope === "active"}
          onClick={() => setScope("active")}
        >
          Đang xử lý
        </button>
        <button
          type="button"
          role="tab"
          className={scope === "cancelled" ? "active" : undefined}
          aria-selected={scope === "cancelled"}
          onClick={() => setScope("cancelled")}
        >
          Đã hủy{summary.cancelled > 0 ? ` (${summary.cancelled})` : ""}
        </button>
        <button
          type="button"
          role="tab"
          className={scope === "all" ? "active" : undefined}
          aria-selected={scope === "all"}
          onClick={() => setScope("all")}
        >
          Tất cả
        </button>
      </div>

      {loading && <p className="loading-state">Đang tải các mẻ sản xuất…</p>}
      {!loading && visibleOrders.length === 0 && (
        <EmptyState
          title={scope === "cancelled" ? "Không có mẻ đã hủy" : "Chưa có mẻ sản xuất"}
          description={
            scope === "cancelled"
              ? "Các mẻ hủy sẽ xuất hiện ở đây để tra cứu."
              : "Tạo mẻ mới để bắt đầu giữ chỗ nguyên liệu."
          }
        />
      )}
      {visibleOrders.map((order) => (
        <section className="card production-order-card" key={order.id}>
          <header className="ops-data-card__head production-order-card__head">
            <div>
              <h3>{shortRef(order.order_no)}</h3>
              <p className="production-order-card__product">
                {order.order_type === "redistill" ? "Chưng cất lại" : "Mẻ thường"} · {order.product_code}
              </p>
            </div>
            <StatusBadge status={order.status} />
          </header>

          <dl className="ops-data-card__grid production-order-card__grid">
            <div>
              <dt>Số lượng kế hoạch</dt>
              <dd>{Number(order.planned_qty).toLocaleString("vi-VN")} kg</dd>
            </div>
            <div>
              <dt>Lô hoàn thành</dt>
              <dd>{order.output_batch_no ? shortRef(order.output_batch_no) : "—"}</dd>
            </div>
            <div>
              <dt>Hạn dùng NVL (FEFO)</dt>
              <dd>
                {(() => {
                  const dates = (reservations[order.id] ?? [])
                    .map((item) => item.expiry_date)
                    .filter((value): value is string => Boolean(value))
                    .sort();
                  if (dates.length === 0) {
                    return order.status === "draft" ? "Sau khi duyệt mẻ" : "—";
                  }
                  return new Date(`${dates[0]}T00:00:00`).toLocaleDateString("vi-VN");
                })()}
              </dd>
            </div>
          </dl>

          <div className="production-order-card__reservations">
            <h4>Phân bổ nguyên liệu (theo hạn dùng sớm nhất)</h4>
            {(reservations[order.id] ?? []).length === 0 ? (
              <p className="production-order-card__empty">
                {order.status === "cancelled"
                  ? "Mẻ đã hủy — không còn giữ chỗ nguyên liệu."
                  : order.status === "draft"
                    ? "Chưa giữ chỗ. Quản lý nhà máy bấm «Duyệt và giữ chỗ nguyên liệu» sẽ phân bổ lô có hạn dùng sớm nhất (FEFO)."
                    : "Chưa có giữ chỗ nguyên liệu cho mẻ này."}
              </p>
            ) : (
              <ul className="ops-card-list production-reservation-list">
                {reservations[order.id].map((item) => (
                  <li key={item.id} className="ops-mini-card production-reservation-card">
                    <div className="production-reservation-card__head">
                      <strong>{shortRef(item.batch_no)}</strong>
                      <StatusBadge status={item.status} />
                    </div>
                    <dl className="production-reservation-card__meta">
                      <div>
                        <dt>Số lượng</dt>
                        <dd>{Number(item.quantity).toLocaleString("vi-VN")} kg</dd>
                      </div>
                      <div>
                        <dt>Hạn dùng</dt>
                        <dd className="production-reservation-card__expiry">
                          {item.expiry_date
                            ? new Date(`${item.expiry_date}T00:00:00`).toLocaleDateString("vi-VN")
                            : "Không có hạn dùng"}
                        </dd>
                      </div>
                    </dl>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {(order.status === "draft" && canApprove) ||
          (order.status === "approved" && canProd) ||
          (order.status !== "done" && order.status !== "cancelled") ? (
            <ActionBar align="start">
              {order.status === "draft" && canApprove && (
                <button
                  type="button"
                  className="secondary"
                  disabled={busy}
                  onClick={() =>
                    runAction(() => approveProductionOrder(order.id), "Đã duyệt và giữ chỗ nguyên liệu.")
                  }
                >
                  {order.order_type === "redistill"
                    ? "Duyệt và giữ chỗ thành phẩm thô"
                    : "Duyệt và giữ chỗ dầu quế"}
                </button>
              )}
              {order.status === "approved" && canProd && (
                <button
                  type="button"
                  disabled={busy}
                  onClick={() =>
                    runAction(() => startProductionOrder(order.id, []), "Đã bắt đầu mẻ và xuất nguyên liệu.")
                  }
                >
                  Bắt đầu sản xuất
                </button>
              )}
              {order.status !== "done" && order.status !== "cancelled" && (
                <button
                  type="button"
                  className="secondary"
                  disabled={busy}
                  onClick={() => runAction(() => cancelProductionOrder(order.id), "Đã hủy mẻ và hoàn tồn giữ chỗ.")}
                >
                  Hủy mẻ
                </button>
              )}
            </ActionBar>
          ) : null}

          {order.status === "running" && canProd && (
            <section className="card production-run-panel" aria-label={`Điểm kiểm soát 2 và hoàn thành mẻ ${shortRef(order.order_no)}`}>
              <header className="ops-form-head">
                <div>
                  <h3>Điểm kiểm soát 2 và hoàn thành mẻ</h3>
                  <p>Nhập nhiệt độ đỉnh và hàm lượng thành phần chính, sau đó ghi nhận trước khi hoàn thành mẻ.</p>
                </div>
              </header>
              <div className="form-grid production-run-panel__grid">
                <label>
                  Nhiệt độ đỉnh (°C)
                  <input value={tTop} onChange={(event) => setTTop(event.target.value)} type="number" step="0.1" />
                </label>
                <label>
                  Hàm lượng thành phần chính (%)
                  <input value={tCa} onChange={(event) => setTCa(event.target.value)} type="number" step="0.01" />
                </label>
                <div className="full production-run-panel__actions">
                  <button
                    type="button"
                    className="secondary"
                    disabled={busy}
                    onClick={() =>
                      runAction(
                        () =>
                          addOperation(order.id, {
                            step: "chung_cat",
                            t_top: Number(String(tTop).replace(",", ".")),
                            t_ca_percent: Number(String(tCa).replace(",", ".")),
                          }),
                        "Đã ghi thông số vận hành và điểm kiểm soát 2.",
                      )
                    }
                  >
                    Ghi điểm kiểm soát 2
                  </button>
                </div>
                {(() => {
                  const recorded = operations[order.id] ?? [];
                  const ccp2Fail = recorded.some((row) => row.ccp2_status === "fail");
                  const choice = ccp2Fail ? "btp" : (finishAs[order.id] ?? "tp");
                  const issued = (reservations[order.id] ?? []).reduce((sum, item) => sum + Number(item.quantity), 0);
                  const inputKg = issued > 0 ? issued : Number(order.planned_qty);
                  const outputKg = Number(String(actualQty).replace(",", "."));
                  const outputReady = Number.isFinite(outputKg) && outputKg > 0;
                  const overInput = outputReady && outputKg > inputKg + 0.0005;
                  const productCode = choice === "tp" ? "TP-TCA" : "BTP-THO";
                  const lossKg = outputReady ? Math.max(inputKg - outputKg, 0) : inputKg;
                  return (
                    <fieldset className="full production-finish-choice">
                      <legend>Kết quả mẻ</legend>
                      <div className="production-finish-choice__options">
                        <label className="production-finish-choice__option">
                          <input
                            type="radio"
                            name={`finish-${order.id}`}
                            checked={choice === "tp"}
                            disabled={ccp2Fail}
                            onChange={() => setFinishAs((current) => ({ ...current, [order.id]: "tp" }))}
                          />
                          Đủ đóng thành phẩm
                        </label>
                        <label className="production-finish-choice__option">
                          <input
                            type="radio"
                            name={`finish-${order.id}`}
                            checked={choice === "btp"}
                            onChange={() => setFinishAs((current) => ({ ...current, [order.id]: "btp" }))}
                          />
                          Giữ thành phẩm thô
                        </label>
                      </div>
                      {ccp2Fail && (
                        <p className="production-create__hint">
                          Điểm kiểm soát 2 chưa đạt — không đóng thành phẩm. Phần cất ra được giữ thành lô BTP-THO.
                        </p>
                      )}
                      <label>
                        Sản lượng thực tế (kg)
                        <input
                          value={actualQty}
                          onChange={(event) => setActualQty(event.target.value)}
                          type="number"
                          min="0.1"
                          max={inputKg}
                          step="0.1"
                        />
                      </label>
                      <YieldDemo />
                      {overInput ? (
                        <p className="error">
                          Mẻ đã xuất {kg(inputKg)} kg. Ghi {kg(outputKg)} kg lớn hơn nguyên liệu — không tạo lô.
                          Hãy ghi một số không quá {kg(inputKg)} kg.
                        </p>
                      ) : (
                        <p className="production-create__hint">
                          Mẻ đã xuất {kg(inputKg)} kg.
                          {outputReady
                            ? ` Ghi ${kg(outputKg)} kg và ${choice === "tp" ? "đóng thành phẩm" : "giữ thành phẩm thô"} → tạo đúng ${kg(outputKg)} kg ${productCode}. Hao ${kg(lossKg)} kg không vào kho.`
                            : " Ghi sản lượng không lớn hơn số đã xuất. Một lựa chọn chỉ tạo một lô."}
                        </p>
                      )}
                      <div className="production-run-panel__actions">
                        <button
                          type="button"
                          disabled={busy || overInput || !outputReady}
                          onClick={() =>
                            runAction(
                              () => completeProductionOrder(order.id, Number(actualQty), choice === "tp"),
                              choice === "tp"
                                ? "Đã hoàn thành mẻ — lô thành phẩm chờ giải phóng."
                                : "Đã hoàn thành mẻ — lô thành phẩm thô chờ giải phóng.",
                            )
                          }
                        >
                          Hoàn thành mẻ
                        </button>
                      </div>
                    </fieldset>
                  );
                })()}
              </div>
            </section>
          )}
        </section>
      ))}
    </div>
  );
}
