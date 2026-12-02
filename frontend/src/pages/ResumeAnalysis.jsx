import { Link } from "react-router-dom";
import { FiUploadCloud } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import SectionAnalysisCard from "../components/analysis/SectionAnalysisCard";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { useLoadedAnalysis } from "../hooks/useLoadedAnalysis";

export default function ResumeAnalysis() {
  const { analysis, loading, error, setError } = useLoadedAnalysis();

  return (
    <SidebarLayout
      title="Resume Section Analysis"
      subtitle="Detailed inspection of all 14 standard resume sections, detected content, and role relevance."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading 14-section resume analysis..." />
      ) : !analysis ? (
        <div className="cp-card p-5 text-center">
          <h5 className="fw-bold mb-2">No Resume Analysis Selected</h5>
          <p className="text-muted mb-3">
            Upload your CV and choose a target job role to inspect every section.
          </p>
          <Link to="/upload" className="btn cp-btn-primary d-inline-flex align-items-center gap-2">
            <FiUploadCloud /> Upload & Analyze Resume
          </Link>
        </div>
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="cp-card p-3 d-flex flex-wrap justify-content-between align-items-center gap-2">
            <div>
              <span className="text-muted small">Analyzed File:</span>{" "}
              <strong>{analysis.resume_filename}</strong>{" "}
              <span className="text-muted mx-2">|</span>
              <span className="text-muted small">Target Role:</span>{" "}
              <strong style={{ color: "#6d28d9" }}>{analysis.target_role_title}</strong>
            </div>
            <div className="d-flex gap-2">
              <Link to={`/ats-results/${analysis.id}`} className="btn btn-sm btn-outline-primary">
                ATS Results
              </Link>
              <Link to={`/recommendations/${analysis.id}`} className="btn btn-sm cp-btn-primary">
                Recommendations & PDF
              </Link>
            </div>
          </div>

          <div className="row g-3">
            {(analysis.section_analysis || []).map((section) => (
              <div className="col-md-6 col-xl-4" key={section.section_key}>
                <SectionAnalysisCard section={section} />
              </div>
            ))}
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
