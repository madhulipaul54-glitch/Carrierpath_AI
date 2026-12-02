import { getScoreColor } from "../../utils/formatters";
import ScoreBadge from "../common/ScoreBadge";

export default function CircularScoreGauge({ score = 0, label = "", title = "ATS Compatibility" }) {
  const normalized = Math.max(0, Math.min(100, Number(score) || 0));
  const radius = 64;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (normalized / 100) * circumference;
  const strokeColor = getScoreColor(normalized);

  return (
    <div className="d-flex flex-column align-items-center text-center">
      <div className="position-relative d-inline-flex align-items-center justify-content-center">
        <svg width="160" height="160" style={{ transform: "rotate(-90deg)" }}>
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="transparent"
            stroke="#e2e8f0"
            strokeWidth="12"
          />
          <circle
            cx="80"
            cy="80"
            r={radius}
            fill="transparent"
            stroke={strokeColor}
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={dashOffset}
            style={{ transition: "stroke-dashoffset 0.7s ease" }}
          />
        </svg>
        <div className="position-absolute text-center">
          <div className="fw-extrabold fs-2 lh-1" style={{ color: "#0b1530" }}>
            {Math.round(normalized)}%
          </div>
          <div className="text-muted" style={{ fontSize: "0.75rem" }}>
            out of 100
          </div>
        </div>
      </div>
      <div className="fw-bold mt-2 mb-1" style={{ color: "#0b1530" }}>
        {title}
      </div>
      {label && <ScoreBadge label={label} score={normalized} />}
    </div>
  );
}
