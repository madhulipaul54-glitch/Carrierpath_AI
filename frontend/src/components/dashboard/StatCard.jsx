export default function StatCard({ title, value, subtitle, icon, accent = "#6d28d9" }) {
  return (
    <div className="cp-card p-3 h-100">
      <div className="d-flex justify-content-between align-items-start">
        <div>
          <div className="text-muted small fw-semibold text-uppercase">{title}</div>
          <div className="fs-3 fw-bold mt-1" style={{ color: "#0b1530" }}>
            {value}
          </div>
          {subtitle && <div className="text-muted small mt-1">{subtitle}</div>}
        </div>
        <div
          className="rounded-3 d-flex align-items-center justify-content-center"
          style={{
            width: 44,
            height: 44,
            backgroundColor: `${accent}18`,
            color: accent,
          }}
        >
          {icon}
        </div>
      </div>
    </div>
  );
}
