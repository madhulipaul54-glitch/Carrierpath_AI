import { useState } from "react";
import { Link } from "react-router-dom";
import { FiDownload, FiInfo, FiUploadCloud } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import CircularScoreGauge from "../components/analysis/CircularScoreGauge";
import CategoryBreakdownChart from "../components/analysis/CategoryBreakdownChart";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { useLoadedAnalysis } from "../hooks/useLoadedAnalysis";
import { analysisService } from "../services/analysisService";
import { extractApiError } from "../utils/formatters";

export default function ATSResults() {
  const { analysis, loading, error, setError } = useLoadedAnalysis();
  const [downloading, setDownloading] = useState(false);

  const handleDownload = async () => {
    if (!analysis) return;
    setDownloading(true);
    try {
      await analysisService.downloadReport(analysis.id);
    } catch (err) {
      setError(extractApiError(err, "Failed to download PDF report."));
    } finally {
      setDownloading(false);
    }
  };

  return (
    <SidebarLayout
      title="ATS Compatibility Results"
      subtitle="Transparent weighted ATS compatibility score, category breakdown, and keyword coverage."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading ATS compatibility results..." />
      ) : !analysis ? (
        <div className="cp-card p-5 text-center">
          <h5 className="fw-bold mb-2">No ATS Results Available Yet</h5>
          <p className="text-muted mb-3">
            Upload a resume and select a job role to compute your estimated ATS compatibility score.
          </p>
          <Link to="/upload" className="btn cp-btn-primary d-inline-flex align-items-center gap-2">
            <FiUploadCloud /> Upload & Analyze
          </Link>
        </div>
      ) : (
        <div className="d-flex flex-column gap-4">
          <div className="row g-4">
            <div className="col-lg-4">
              <div className="cp-card p-4 h-100 d-flex flex-column align-items-center justify-content-center">
                <CircularScoreGauge
                  score={analysis.ats_score}
                  label={analysis.score_label}
                  title={`ATS Match: ${analysis.target_role_title}`}
                />
                <button
                  type="button"
                  onClick={handleDownload}
                  disabled={downloading}
                  className="btn cp-btn-navy mt-4 w-100 d-flex align-items-center justify-content-center gap-2"
                >
                  <FiDownload />
                  <span>{downloading ? "Generating PDF..." : "Download PDF Report"}</span>
                </button>
              </div>
            </div>

            <div className="col-lg-8">
              <div className="cp-card p-4 h-100">
                <h5 className="fw-bold mb-3" style={{ color: "#0b1530" }}>
                  Weighted Category Breakdown
                </h5>
                <CategoryBreakdownChart atsDetail={analysis.ats_detail} />
              </div>
            </div>
          </div>

          <div className="row g-4">
            <div className="col-md-6">
              <div className="cp-card p-4 h-100">
                <h6 className="fw-bold text-success mb-2">
                  Matched Keywords ({analysis.ats_detail?.matched_keywords?.length || 0})
                </h6>
                <div className="d-flex flex-wrap gap-2">
                  {analysis.ats_detail?.matched_keywords?.length > 0 ? (
                    analysis.ats_detail.matched_keywords.map((kw, i) => (
                      <span key={i} className="cp-pill cp-pill-success">
                        {kw}
                      </span>
                    ))
                  ) : (
                    <span className="text-muted small">No target keywords matched.</span>
                  )}
                </div>
              </div>
            </div>

            <div className="col-md-6">
              <div className="cp-card p-4 h-100">
                <h6 className="fw-bold text-danger mb-2">
                  Missing Keywords ({analysis.ats_detail?.missing_keywords?.length || 0})
                </h6>
                <div className="d-flex flex-wrap gap-2">
                  {analysis.ats_detail?.missing_keywords?.length > 0 ? (
                    analysis.ats_detail.missing_keywords.map((kw, i) => (
                      <span key={i} className="cp-pill cp-pill-danger">
                        {kw}
                      </span>
                    ))
                  ) : (
                    <span className="text-success small">Great! All target keywords found.</span>
                  )}
                </div>
              </div>
            </div>
          </div>

          <div className="cp-card p-4">
            <h6 className="fw-bold d-flex align-items-center gap-2" style={{ color: "#0b1530" }}>
              <FiInfo style={{ color: "#6d28d9" }} /> Score Explanation & Methodology
            </h6>
            <p className="mb-2 small text-dark">{analysis.ats_detail?.explanation}</p>
            <div className="alert alert-light border small mb-0 text-muted">
              <strong>Disclaimer:</strong>{" "}
              {analysis.scoring_methodology?.disclaimer ||
                "This is an estimated compatibility score generated by CareerPath AI and not an actual employer ATS result."}
            </div>
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
