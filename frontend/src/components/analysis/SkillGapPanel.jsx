import { FiCheck, FiPlusCircle, FiX } from "react-icons/fi";

export default function SkillGapPanel({ skills = [] }) {
  const matched = skills.filter((s) => s.status === "matched");
  const missing = skills.filter((s) => s.status === "missing");
  const recommended = skills.filter((s) => s.status === "recommended");

  return (
    <div className="row g-3">
      <div className="col-md-4">
        <div className="cp-card p-3 h-100 border-top border-4 border-success">
          <h6 className="fw-bold text-success d-flex align-items-center gap-2">
            <FiCheck /> Matched Skills ({matched.length})
          </h6>
          <p className="text-muted small">Skills already found in your resume.</p>
          <div className="d-flex flex-wrap gap-2">
            {matched.length > 0 ? (
              matched.map((s, idx) => (
                <span key={idx} className="cp-pill cp-pill-success">
                  {s.name}
                </span>
              ))
            ) : (
              <span className="text-muted small">No matched skills detected yet.</span>
            )}
          </div>
        </div>
      </div>

      <div className="col-md-4">
        <div className="cp-card p-3 h-100 border-top border-4 border-danger">
          <h6 className="fw-bold text-danger d-flex align-items-center gap-2">
            <FiX /> Missing Required Skills ({missing.length})
          </h6>
          <p className="text-muted small">High-priority skills expected for this target role.</p>
          <div className="d-flex flex-wrap gap-2">
            {missing.length > 0 ? (
              missing.map((s, idx) => (
                <span key={idx} className="cp-pill cp-pill-danger">
                  {s.name}
                </span>
              ))
            ) : (
              <span className="text-success small">No core required skills missing!</span>
            )}
          </div>
        </div>
      </div>

      <div className="col-md-4">
        <div className="cp-card p-3 h-100 border-top border-4" style={{ borderColor: "#6d28d9" }}>
          <h6 className="fw-bold d-flex align-items-center gap-2" style={{ color: "#6d28d9" }}>
            <FiPlusCircle /> Recommended Bonus Skills ({recommended.length})
          </h6>
          <p className="text-muted small">Preferred tools that boost shortlisting strength.</p>
          <div className="d-flex flex-wrap gap-2">
            {recommended.length > 0 ? (
              recommended.map((s, idx) => (
                <span key={idx} className="cp-pill cp-pill-purple">
                  {s.name}
                </span>
              ))
            ) : (
              <span className="text-muted small">All preferred bonus skills covered.</span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
