import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { FiArrowRight } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import JobRoleSelector from "../components/resume/JobRoleSelector";
import LoadingSpinner from "../components/common/LoadingSpinner";
import ErrorAlert from "../components/common/ErrorAlert";
import { analysisService } from "../services/analysisService";
import { useAnalysis } from "../hooks/useAnalysis";
import { extractApiError } from "../utils/formatters";

export default function JobRoleSelection() {
  const {
    selectedRole,
    setSelectedRole,
    customRoleTitle,
    setCustomRoleTitle,
    jobDescriptionText,
    setJobDescriptionText,
  } = useAnalysis();

  const [roles, setRoles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    (async () => {
      try {
        const list = await analysisService.getJobRoles();
        setRoles(list);
        if (!selectedRole && list.length > 0) {
          setSelectedRole(list[0]);
        }
      } catch (err) {
        setError(extractApiError(err, "Unable to fetch job roles."));
      } finally {
        setLoading(false);
      }
    })();
  }, [selectedRole, setSelectedRole]);

  const handleContinue = () => {
    if (!selectedRole && !customRoleTitle.trim()) {
      setError("Please select a target job role or enter a custom role title.");
      return;
    }
    navigate("/upload");
  };

  return (
    <SidebarLayout
      title="Job Role Selection"
      subtitle="Choose your target job role and optionally paste an actual job description for higher matching accuracy."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      {loading ? (
        <LoadingSpinner text="Loading job roles..." />
      ) : (
        <div className="cp-card p-4">
          <JobRoleSelector
            roles={roles}
            selectedRole={selectedRole}
            onSelectRole={setSelectedRole}
            customRoleTitle={customRoleTitle}
            onCustomRoleChange={setCustomRoleTitle}
            jobDescriptionText={jobDescriptionText}
            onJobDescriptionChange={setJobDescriptionText}
          />

          <div className="d-flex justify-content-end mt-4 pt-3 border-top">
            <button
              type="button"
              className="btn cp-btn-primary d-flex align-items-center gap-2"
              onClick={handleContinue}
            >
              <span>Continue to Resume Upload</span>
              <FiArrowRight />
            </button>
          </div>
        </div>
      )}
    </SidebarLayout>
  );
}
