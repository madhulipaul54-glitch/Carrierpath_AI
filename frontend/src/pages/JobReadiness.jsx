import { Link } from "react-router-dom";
import { FiActivity, FiUploadCloud } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import CircularScoreGauge from "../components/analysis/CircularScoreGauge";
import SkillGapPanel from "../components/analysis/SkillGapPanel";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { useLoadedAnalysis } from "../hooks/useLoadedAnalysis";
import { getReadinessBadgeClass } from "../utils/formatters";

export default function JobReadiness() {
  const { analysis, loading, error, setError } = useLoadedAnalysis();

  return (
    <SidebarLayout
      title="Job Readiness Prediction"
      subtitle="Evaluates your interview readiness category based on ATS match, technical skills, and project alignment."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading job readiness assessment..." />
      ) : !analysis ? (
        <div className="cp-card p-5 text-center">
          <h5 className="fw-bold mb-2">No Readiness Assessment Available</h5>
          <p className="text-muted mb-3">
            Upload a resume and choose your target job role to evaluate interview readiness.
          </p>
          <Link to="/upload" className="btn cp-btn-primary d-inline-flex align-items-center gap-2">
            <FiUploadCloud /> Upload & Analyze
          </Link>
        </div>
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="row g-4">
            <div className="col-lg-4">
              <div className="cp-card p-4 h-100 d-flex flex-column align-items-center justify-content-center text-center">
                <CircularScoreGauge
                  score={analysis.readiness_score}
                  title="Job Readiness Score"
                />
                <div className="mt-2">
                  <span className={getReadinessBadgeClass(analysis.readiness_category)}>
                    <FiActivity size={14} /> {analysis.readiness_category}
                  </span>
                </div>
              </div>
            </div>

            <div className="col-lg-8">
              <div className="cp-card p-4 h-100 d-flex flex-column justify-content-between">
                <div>
                  <div className="small text-muted fw-semibold">TARGET ROLE</div>
                  <h4 className="fw-bold mb-3" style={{ color: "#0b1530" }}>
                    {analysis.target_role_title}
                  </h4>

                  <div className="row g-3 mb-3">
                    <div className="col-sm-4">
                      <div className="p-3 rounded-3 bg-light">
                        <div className="small text-muted">ATS Compatibility</div>
                        <div className="fs-5 fw-bold">{analysis.ats_score}%</div>
                      </div>
                    </div>
                    <div className="col-sm-4">
                      <div className="p-3 rounded-3 bg-light">
                        <div className="small text-muted">Technical Skills</div>
                        <div className="fs-5 fw-bold">
                          {analysis.ats_detail?.technical_skills_score}%
                        </div>
                      </div>
                    </div>
                    <div className="col-sm-4">
                      <div className="p-3 rounded-3 bg-light">
                        <div className="small text-muted">Project Relevance</div>
                        <div className="fs-5 fw-bold">
                          {analysis.ats_detail?.project_relevance_score}%
                        </div>
                      </div>
                    </div>
                  </div>

                  <h6 className="fw-bold" style={{ color: "#0b1530" }}>
                    Assessment Rationale
                  </h6>
                  <p className="small text-dark mb-0">{analysis.readiness_explanation}</p>
                </div>

                <div className="d-flex flex-wrap gap-2 mt-3 pt-3 border-top">
                  <Link to={`/skill-gap/${analysis.id}`} className="btn btn-sm btn-outline-primary">
                    View Full Skill Gap
                  </Link>
                  <Link to={`/recommendations/${analysis.id}`} className="btn btn-sm cp-btn-primary">
                    View Improvement Plan
                  </Link>
                </div>
              </div>
            </div>
          </div>

          <SkillGapPanel skills={analysis.skills} />
        </div>
      )}
    </SidebarLayout>
  );
}
