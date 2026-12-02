import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { FiDownload, FiEye } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { analysisService } from "../services/analysisService";
import { useAnalysis } from "../hooks/useAnalysis";
import {
  extractApiError,
  formatDateTime,
  getReadinessBadgeClass,
} from "../utils/formatters";

export default function History() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const { setCurrentAnalysis } = useAnalysis();
  const navigate = useNavigate();

  useEffect(() => {
    (async () => {
      try {
        const data = await analysisService.getHistory();
        setItems(data);
      } catch (err) {
        setError(extractApiError(err, "Failed to load analysis history."));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const openReport = async (analysisId) => {
    try {
      const detail = await analysisService.getAnalysis(analysisId);
      setCurrentAnalysis(detail);
      navigate(`/ats-results/${analysisId}`);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const downloadPdf = async (analysisId) => {
    try {
      await analysisService.downloadReport(analysisId);
    } catch (err) {
      setError(extractApiError(err, "Unable to download PDF report."));
    }
  };

  return (
    <SidebarLayout
      title="Analysis History"
      subtitle="Review all your previous resume evaluations, ATS scores, and downloadable PDF reports."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading analysis history..." />
      ) : items.length === 0 ? (
        <div className="cp-card p-5 text-center text-muted">
          No analysis history found yet. Upload a resume to create your first analysis.
        </div>
      ) : (
        <div className="cp-card p-3">
          <div className="table-responsive">
            <table className="table align-middle mb-0">
              <thead>
                <tr className="small text-muted text-uppercase">
                  <th>Resume File</th>
                  <th>Target Job Role</th>
                  <th>ATS Score</th>
                  <th>Readiness</th>
                  <th>Analyzed On</th>
                  <th className="text-end">Actions</th>
                </tr>
              </thead>
              <tbody>
                {items.map((item) => (
                  <tr key={item.id}>
                    <td className="fw-semibold">{item.resume_filename}</td>
                    <td>{item.target_role_title}</td>
                    <td>
                      <span className="fw-bold" style={{ color: "#6d28d9" }}>
                        {item.ats_score}%
                      </span>
                    </td>
                    <td>
                      <span className={getReadinessBadgeClass(item.readiness_category)}>
                        {item.readiness_category}
                      </span>
                    </td>
                    <td className="small text-muted">{formatDateTime(item.created_at)}</td>
                    <td className="text-end">
                      <div className="d-inline-flex gap-2">
                        <button
                          type="button"
                          className="btn btn-sm btn-outline-primary d-inline-flex align-items-center gap-1"
                          onClick={() => openReport(item.analysis_id)}
                        >
                          <FiEye size={14} /> View
                        </button>
                        <button
                          type="button"
                          className="btn btn-sm cp-btn-navy d-inline-flex align-items-center gap-1"
                          onClick={() => downloadPdf(item.analysis_id)}
                        >
                          <FiDownload size={14} /> PDF
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
