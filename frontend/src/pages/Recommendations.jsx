import { useState } from "react";
import { Link } from "react-router-dom";
import { FiAward, FiDownload, FiUploadCloud } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { useLoadedAnalysis } from "../hooks/useLoadedAnalysis";
import { analysisService } from "../services/analysisService";
import { extractApiError } from "../utils/formatters";

export default function Recommendations() {
  const { analysis, loading, error, setError } = useLoadedAnalysis();
  const [downloading, setDownloading] = useState(false);

  const handleDownload = async () => {
    if (!analysis) return;
    setDownloading(true);
    try {
      await analysisService.downloadReport(analysis.id);
    } catch (err) {
      setError(extractApiError(err, "Unable to generate PDF report."));
    } finally {
      setDownloading(false);
    }
  };

  const priorityClass = (priority) => {
    if (priority === "high") return "cp-pill cp-pill-danger";
    if (priority === "medium") return "cp-pill cp-pill-warning";
    return "cp-pill cp-pill-purple";
  };

  return (
    <SidebarLayout
      title="Personalized Recommendations"
      subtitle="Prioritized improvements tailored from your actual resume sections, skills, and target job role."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading personalized recommendations..." />
      ) : !analysis ? (
        <div className="cp-card p-5 text-center">
          <h5 className="fw-bold mb-2">No Recommendations Yet</h5>
          <p className="text-muted mb-3">
            Run a resume analysis first to receive targeted improvement steps and a PDF report.
          </p>
          <Link to="/upload" className="btn cp-btn-primary d-inline-flex align-items-center gap-2">
            <FiUploadCloud /> Upload & Analyze
          </Link>
        </div>
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="cp-card p-4 d-flex flex-wrap justify-content-between align-items-center gap-3">
            <div>
              <h5 className="fw-bold mb-1" style={{ color: "#0b1530" }}>
                Action Plan for {analysis.target_role_title}
              </h5>
              <p className="text-muted small mb-0">
                Download your complete ATS, section-wise, and readiness report as a PDF.
              </p>
            </div>
            <button
              type="button"
              onClick={handleDownload}
              disabled={downloading}
              className="btn cp-btn-primary d-flex align-items-center gap-2"
            >
              <FiDownload />
              <span>{downloading ? "Preparing PDF..." : "Download Full PDF Report"}</span>
            </button>
          </div>

          <div className="d-flex flex-column gap-3">
            {(analysis.recommendations || []).map((rec, idx) => (
              <div className="cp-card p-4" key={idx}>
                <div className="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2">
                  <div className="d-flex align-items-center gap-2">
                    <FiAward style={{ color: "#6d28d9" }} />
                    <h6 className="fw-bold mb-0" style={{ color: "#0b1530" }}>
                      {rec.title}
                    </h6>
                  </div>
                  <div className="d-flex align-items-center gap-2">
                    <span className="badge bg-light text-dark border">{rec.section_name}</span>
                    <span className={priorityClass(rec.priority)}>
                      {rec.priority.toUpperCase()} PRIORITY
                    </span>
                  </div>
                </div>
                <p className="small text-muted mb-2">{rec.description}</p>
                <div className="p-2 px-3 rounded-3 small" style={{ backgroundColor: "#f8fafc" }}>
                  <strong style={{ color: "#5b21b6" }}>Recommended Action:</strong> {rec.action_item}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
