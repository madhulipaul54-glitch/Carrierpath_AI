import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  FiActivity,
  FiBarChart2,
  FiFileText,
  FiTrendingUp,
  FiUploadCloud,
} from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import StatCard from "../components/dashboard/StatCard";
import ScoreTrendChart from "../components/dashboard/ScoreTrendChart";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { analysisService } from "../services/analysisService";
import { useAnalysis } from "../hooks/useAnalysis";
import {
  extractApiError,
  formatDateTime,
  getReadinessBadgeClass,
} from "../utils/formatters";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { setCurrentAnalysis } = useAnalysis();
  const navigate = useNavigate();

  useEffect(() => {
    let mounted = true;
    (async () => {
      try {
        const data = await analysisService.getDashboardStats();
        if (!mounted) return;
        setStats(data);
        if (data.latest_analysis_id) {
          const latest = await analysisService.getAnalysis(data.latest_analysis_id);
          if (mounted) setCurrentAnalysis(latest);
        }
      } catch (err) {
        if (mounted) setError(extractApiError(err, "Failed to load dashboard statistics."));
      } finally {
        if (mounted) setLoading(false);
      }
    })();
    return () => {
      mounted = false;
    };
  }, [setCurrentAnalysis]);

  const handleOpenAnalysis = async (analysisId) => {
    try {
      const detail = await analysisService.getAnalysis(analysisId);
      setCurrentAnalysis(detail);
      navigate(`/ats-results/${analysisId}`);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <SidebarLayout
      title="Dashboard"
      subtitle="Overview of your resume analyses, ATS compatibility scores, and job readiness."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading your analytics..." />
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 cp-card p-4 cp-hero-gradient border-0">
            <div>
              <h4 className="fw-bold mb-1">Ready to evaluate your CV for a target role?</h4>
              <p className="mb-0 text-light opacity-75 small">
                Choose a job role, upload your resume (PDF, DOCX, TXT, JPG), and inspect all 14 sections.
              </p>
            </div>
            <div className="d-flex gap-2">
              <Link to="/job-roles" className="btn btn-outline-light fw-semibold">
                Select Job Role
              </Link>
              <Link
                to="/upload"
                className="btn btn-light fw-semibold d-flex align-items-center gap-2"
                style={{ color: "#0b1530" }}
              >
                <FiUploadCloud /> Upload & Analyze
              </Link>
            </div>
          </div>

          <div className="row g-3">
            <div className="col-sm-6 col-xl-3">
              <StatCard
                title="Resumes Analyzed"
                value={stats?.total_resumes_analyzed ?? 0}
                subtitle={`${stats?.total_resumes_uploaded ?? 0} total files uploaded`}
                icon={<FiFileText size={22} />}
                accent="#1b2f5e"
              />
            </div>
            <div className="col-sm-6 col-xl-3">
              <StatCard
                title="Latest ATS Score"
                value={stats?.latest_ats_score != null ? `${stats.latest_ats_score}%` : "—"}
                subtitle={stats?.latest_target_role || "No analysis yet"}
                icon={<FiBarChart2 size={22} />}
                accent="#6d28d9"
              />
            </div>
            <div className="col-sm-6 col-xl-3">
              <StatCard
                title="Average ATS Score"
                value={stats?.average_ats_score != null ? `${stats.average_ats_score}%` : "—"}
                subtitle="Across all evaluations"
                icon={<FiTrendingUp size={22} />}
                accent="#0284c7"
              />
            </div>
            <div className="col-sm-6 col-xl-3">
              <StatCard
                title="Job Readiness"
                value={stats?.latest_readiness_category || "Pending"}
                subtitle="Latest assessment category"
                icon={<FiActivity size={22} />}
                accent="#16a34a"
              />
            </div>
          </div>

          <div className="row g-4">
            <div className="col-lg-7">
              <div className="cp-card p-4 h-100">
                <h5 className="fw-bold mb-3" style={{ color: "#0b1530" }}>
                  ATS Score Trend
                </h5>
                <ScoreTrendChart data={stats?.score_trend || []} />
              </div>
            </div>

            <div className="col-lg-5">
              <div className="cp-card p-4 h-100">
                <div className="d-flex justify-content-between align-items-center mb-3">
                  <h5 className="fw-bold mb-0" style={{ color: "#0b1530" }}>
                    Recent Analyses
                  </h5>
                  <Link to="/history" className="small fw-semibold" style={{ color: "#6d28d9" }}>
                    View All
                  </Link>
                </div>

                {stats?.recent_analyses?.length > 0 ? (
                  <div className="d-flex flex-column gap-2">
                    {stats.recent_analyses.map((item) => (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => handleOpenAnalysis(item.analysis_id)}
                        className="btn text-start border rounded-3 p-3 bg-white hover-shadow"
                      >
                        <div className="d-flex justify-content-between align-items-center">
                          <div className="fw-semibold" style={{ color: "#0b1530" }}>
                            {item.target_role_title}
                          </div>
                          <span className="fw-bold" style={{ color: "#6d28d9" }}>
                            {item.ats_score}%
                          </span>
                        </div>
                        <div className="d-flex justify-content-between align-items-center mt-1">
                          <small className="text-muted text-truncate me-2">
                            {item.resume_filename} • {formatDateTime(item.created_at)}
                          </small>
                          <span className={getReadinessBadgeClass(item.readiness_category)}>
                            {item.readiness_category}
                          </span>
                        </div>
                      </button>
                    ))}
                  </div>
                ) : (
                  <div className="text-center text-muted py-5">
                    No analyses yet. Upload a resume to get started.
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
