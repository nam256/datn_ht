import type { DashboardCharts as Charts } from "../api";

const MIX_COLOR: Record<string, string> = {
  in_stock: "#0f766e",
  low: "#d97706",
  out: "#dc2626",
};

function formatKg(value: number): string {
  return value.toLocaleString("vi-VN", { maximumFractionDigits: 1 });
}

function Donut({ slices }: { slices: Charts["stock_mix"] }) {
  const total = slices.reduce((sum, slice) => sum + slice.count, 0);
  const radius = 42;
  const circumference = 2 * Math.PI * radius;
  let drawn = 0;
  return (
    <div className="dash-donut">
      <svg viewBox="0 0 120 120" role="img" aria-label="Tỷ lệ mặt hàng theo tình trạng tồn">
        <circle cx="60" cy="60" r={radius} className="dash-donut__track" />
        {total > 0 &&
          slices.map((slice) => {
            const length = (slice.count / total) * circumference;
            const gap = slice.count > 0 && slices.filter((item) => item.count > 0).length > 1 ? 2 : 0;
            const visible = Math.max(length - gap, 0);
            const node = (
              <circle
                key={slice.key}
                cx="60"
                cy="60"
                r={radius}
                fill="none"
                stroke={MIX_COLOR[slice.key] ?? "#64748b"}
                strokeWidth="14"
                strokeDasharray={`${visible} ${circumference - visible}`}
                strokeDashoffset={-drawn}
                transform="rotate(-90 60 60)"
              >
                <title>{`${slice.label}: ${slice.count}`}</title>
              </circle>
            );
            drawn += length;
            return node;
          })}
        <text x="60" y="56" textAnchor="middle" className="dash-donut__total">
          {total}
        </text>
        <text x="60" y="72" textAnchor="middle" className="dash-donut__unit">
          mặt hàng
        </text>
      </svg>
      <ul className="dash-legend">
        {slices.map((slice) => {
          const percent = total > 0 ? Math.round((slice.count / total) * 100) : 0;
          return (
            <li key={slice.key}>
              <span className="dash-swatch" style={{ background: MIX_COLOR[slice.key] }} />
              <span>{slice.label}</span>
              <strong>
                {slice.count} · {percent}%
              </strong>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function FlowLine({ months }: { months: Charts["months"] }) {
  const width = 560;
  const height = 220;
  const pad = { left: 44, right: 12, top: 16, bottom: 32 };
  const max = Math.max(1, ...months.flatMap((point) => [point.inbound_kg, point.outbound_kg]));
  const innerW = width - pad.left - pad.right;
  const innerH = height - pad.top - pad.bottom;
  const xAt = (index: number) =>
    months.length <= 1 ? pad.left + innerW / 2 : pad.left + (index * innerW) / (months.length - 1);
  const yAt = (value: number) => pad.top + (1 - value / max) * innerH;
  const path = (key: "inbound_kg" | "outbound_kg") =>
    months.map((point, index) => `${index === 0 ? "M" : "L"} ${xAt(index)} ${yAt(point[key])}`).join(" ");
  const ticks = [0, max / 2, max];

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="dash-line" role="img" aria-label="Nhập và xuất kho theo tháng">
      {ticks.map((tick) => (
        <g key={tick}>
          <line x1={pad.left} x2={width - pad.right} y1={yAt(tick)} y2={yAt(tick)} className="dash-line__grid" />
          <text x={pad.left - 8} y={yAt(tick) + 4} textAnchor="end" className="dash-line__tick">
            {formatKg(tick)}
          </text>
        </g>
      ))}
      <path d={path("inbound_kg")} className="dash-line__in" />
      <path d={path("outbound_kg")} className="dash-line__out" />
      {months.map((point, index) => (
        <g key={point.month}>
          <circle cx={xAt(index)} cy={yAt(point.inbound_kg)} r="3.5" className="dash-line__in-dot">
            <title>{`${point.label}: nhập ${formatKg(point.inbound_kg)} kg`}</title>
          </circle>
          <circle cx={xAt(index)} cy={yAt(point.outbound_kg)} r="3.5" className="dash-line__out-dot">
            <title>{`${point.label}: xuất ${formatKg(point.outbound_kg)} kg`}</title>
          </circle>
          <text x={xAt(index)} y={height - 8} textAnchor="middle" className="dash-line__tick">
            {point.label}
          </text>
        </g>
      ))}
    </svg>
  );
}

export default function DashboardCharts({ charts }: { charts: Charts }) {
  return (
    <div className="dash-charts">
      <section className="card dash-chart" aria-labelledby="dash-mix">
        <header className="dash-chart__head">
          <h2 id="dash-mix">Tình trạng mặt hàng</h2>
          <p>Còn hàng khi có thể xuất không thấp hơn mức tối thiểu. Hết hàng khi trong kho bằng 0.</p>
        </header>
        <Donut slices={charts.stock_mix} />
      </section>
      <section className="card dash-chart" aria-labelledby="dash-flow">
        <header className="dash-chart__head">
          <h2 id="dash-flow">Nhập và xuất theo tháng</h2>
          <p>Sáu tháng gần nhất, tính theo giờ Việt Nam. Đơn vị kilogram.</p>
        </header>
        <FlowLine months={charts.months} />
        <ul className="dash-legend dash-legend--row">
          <li>
            <span className="dash-swatch dash-swatch--in" />
            <span>Nhập kho</span>
          </li>
          <li>
            <span className="dash-swatch dash-swatch--out" />
            <span>Xuất kho</span>
          </li>
        </ul>
      </section>
    </div>
  );
}
