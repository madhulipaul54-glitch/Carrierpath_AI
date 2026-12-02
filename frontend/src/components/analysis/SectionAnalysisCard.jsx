import { FiAlertTriangle, FiCheckCircle, FiXCircle } from "react-icons/fi";

export default function SectionAnalysisCard({ section }) {
  const statusMap = {
    Present: { cls: "cp-pill-success", icon: <FiCheckCircle size={14} /> },
    Partial: { cls: "cp-pill-warning", icon: <FiAlertTriangle size={14} /> },
    Missing: { cls: "cp-pill-danger", icon: <FiXCircle size={14} /> },
  };
  const badge = statusMap[section.status] || statusMap.Partial;

  return (
    <div className="cp-card p-3 h-100 d-flex flex-column">
      <div className="d-flex justify-content-between align-items-start gap-2 mb-2">
        <div>
          <h6 className="fw-bold mb-0" style={{ color: "#0b1530" }}>
            {section.section_name}
          </h6>
          <small className="text-muted">{section.job_role_relevance}</small>
        </div>
        <div className="text-end flex-shrink-0">
          <span className={`cp-pill ${badge.cls}`}>
            {badge.icon}
            {section.status}
          </span>
          <div className="small fw-bold mt-1" style={{ color: "#0b1530" }}>
            {Math.round(section.score)}/100
          </div>
        </div>
      </div>

      {section.detected_content?.length > 0 && (
        <div className="mt-2">
          <div className="text-muted fw-semibold" style={{ fontSize: "0.75rem" }}>
            DETECTED CONTENT
          </div>
          <ul className="small mb-2 ps-3">
            {section.detected_content.slice(0, 4).map((item, i) => (
              <li key={i} className="text-dark">
                {item}
              </li>
            ))}
          </ul>
        </div>
      )}

      {section.missing_information?.length > 0 && (
        <div className="mt-1">
          <div className="text-danger fw-semibold" style={{ fontSize: "0.75rem" }}>
            MISSING INFORMATION
          </div>
          <ul className="small mb-2 ps-3 text-danger">
            {section.missing_information.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-auto pt-2 border-top">
        <div className="fw-semibold" style={{ fontSize: "0.75rem", color: "#5b21b6" }}>
          SUGGESTION
        </div>
        <div className="small text-muted">
          {section.improvement_suggestions?.[0] || "Looks complete."}
        </div>
      </div>
    </div>
  );
}
