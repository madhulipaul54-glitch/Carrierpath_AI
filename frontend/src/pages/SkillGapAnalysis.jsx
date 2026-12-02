import { Link } from "react-router-dom";
import { FiUploadCloud } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import SkillGapPanel from "../components/analysis/SkillGapPanel";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { useLoadedAnalysis } from "../hooks/useLoadedAnalysis";

export default function SkillGapAnalysis() {
  const { analysis, loading, error, setError } = useLoadedAnalysis();

  return (
    <SidebarLayout
      title="Skill Gap Analysis"
      subtitle="Compare your detected resume skills against the required and preferred skills for your target role."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Analyzing skill gaps..." />
      ) : !analysis ? (
        <div className="cp-card p-5 text-center">
          <h5 className="fw-bold mb-2">No Skill Gap Report Yet</h5>
          <p className="text-muted mb-3">
            Upload your CV and select a job role to see matched, missing, and recommended skills.
          </p>
          <Link to="/upload" className="btn cp-btn-primary d-inline-flex align-items-center gap-2">
            <FiUploadCloud /> Upload & Analyze
          </Link>
        </div>
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="cp-card p-3 d-flex justify-content-between align-items-center flex-wrap gap-2">
            <div>
              <span className="text-muted small">Target Role:</span>{" "}
              <strong style={{ color: "#6d28d9" }}>{analysis.target_role_title}</strong>
            </div>
            <Link to={`/recommendations/${analysis.id}`} className="btn btn-sm cp-btn-primary">
              See Actionable Recommendations
            </Link>
          </div>

          <SkillGapPanel skills={analysis.skills} />
        </div>
      )}
    </SidebarLayout>
  );
}
