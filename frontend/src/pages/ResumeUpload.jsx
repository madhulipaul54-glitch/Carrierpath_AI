import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { FiCpu, FiTrash2 } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import FileUploadDropzone from "../components/resume/FileUploadDropzone";
import ErrorAlert from "../components/common/ErrorAlert";
import { analysisService } from "../services/analysisService";
import { resumeService } from "../services/resumeService";
import { useAnalysis } from "../hooks/useAnalysis";
import { extractApiError, formatDate, formatFileSize } from "../utils/formatters";

export default function ResumeUpload() {
  const {
    selectedRole,
    setSelectedRole,
    customRoleTitle,
    setCustomRoleTitle,
    jobDescriptionText,
    setJobDescriptionText,
    setCurrentAnalysis,
    setLatestResume,
  } = useAnalysis();

  const [roles, setRoles] = useState([]);
  const [existingResumes, setExistingResumes] = useState([]);
  const [selectedExistingId, setSelectedExistingId] = useState("");
  const [file, setFile] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    (async () => {
      try {
        const [roleList, resumeList] = await Promise.all([
          analysisService.getJobRoles(),
          resumeService.listResumes(),
        ]);
        setRoles(roleList);
        if (!selectedRole && roleList.length > 0) {
          setSelectedRole(roleList[0]);
        }
        setExistingResumes(resumeList.items || []);
      } catch (err) {
        setError(extractApiError(err, "Failed to load upload options."));
      }
    })();
  }, [selectedRole, setSelectedRole]);

  const handleAnalyze = async (e) => {
    e.preventDefault();
    setError("");

    if (!file && !selectedExistingId) {
      setError("Please upload a resume file (PDF, DOCX, TXT, JPG) or select a previously uploaded CV.");
      return;
    }

    if (!selectedRole && !customRoleTitle.trim()) {
      setError("Please select a target job role or enter a custom role title.");
      return;
    }

    setSubmitting(true);
    try {
      let resumeId = selectedExistingId ? Number(selectedExistingId) : null;

      if (file) {
        setUploadProgress(15);
        const uploaded = await resumeService.uploadResume(file, (evt) => {
          if (evt.total) {
            setUploadProgress(Math.min(95, Math.round((evt.loaded * 100) / evt.total)));
          }
        });
        setUploadProgress(100);
        setLatestResume(uploaded);
        resumeId = uploaded.id;
      }

      const analysis = await analysisService.analyzeResume({
        resume_id: resumeId,
        job_role_id: selectedRole?.id || null,
        custom_role_title: customRoleTitle.trim() || null,
        job_description_text: jobDescriptionText.trim() || null,
      });

      setCurrentAnalysis(analysis);
      navigate(`/ats-results/${analysis.id}`);
    } catch (err) {
      setError(extractApiError(err, "Resume analysis failed."));
      setUploadProgress(0);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeleteResume = async (id) => {
    try {
      await resumeService.deleteResume(id);
      setExistingResumes((prev) => prev.filter((r) => r.id !== id));
      if (String(selectedExistingId) === String(id)) {
        setSelectedExistingId("");
      }
    } catch (err) {
      setError(extractApiError(err, "Unable to delete resume."));
    }
  };

  return (
    <SidebarLayout
      title="Upload Resume & Run Analysis"
      subtitle="Pick your target job role, upload your CV (PDF, DOCX, TXT, JPG/JPEG), and get instant section & ATS scoring."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />

      <form onSubmit={handleAnalyze} className="row g-4">
        <div className="col-lg-6">
          <div className="cp-card p-4 h-100">
            <h5 className="fw-bold mb-3" style={{ color: "#0b1530" }}>
              1. Target Job Role & Description
            </h5>

            <div className="mb-3">
              <label className="form-label small fw-semibold">Target Job Role</label>
              <select
                className="form-select"
                value={selectedRole?.id || ""}
                onChange={(e) => {
                  const found = roles.find((r) => String(r.id) === e.target.value);
                  setSelectedRole(found || null);
                }}
              >
                <option value="">-- Select a standard role --</option>
                {roles.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.title} ({r.category})
                  </option>
                ))}
              </select>
            </div>

            <div className="mb-3">
              <label className="form-label small fw-semibold">
                Custom Job Role Title (Optional)
              </label>
              <input
                type="text"
                className="form-control"
                placeholder="e.g., Junior Python Backend Engineer"
                value={customRoleTitle}
                onChange={(e) => setCustomRoleTitle(e.target.value)}
              />
            </div>

            <div className="mb-0">
              <label className="form-label small fw-semibold">
                Job Description (Optional — Paste JD for tailored keyword match)
              </label>
              <textarea
                className="form-control"
                rows={6}
                placeholder="Paste the target job description here..."
                value={jobDescriptionText}
                onChange={(e) => setJobDescriptionText(e.target.value)}
              />
            </div>
          </div>
        </div>

        <div className="col-lg-6">
          <div className="cp-card p-4 h-100 d-flex flex-column">
            <h5 className="fw-bold mb-3" style={{ color: "#0b1530" }}>
              2. Upload Resume (PDF, DOCX, TXT, JPG)
            </h5>

            <FileUploadDropzone
              selectedFile={file}
              onFileSelect={(f) => {
                setFile(f);
                if (f) setSelectedExistingId("");
              }}
              onValidationError={setError}
              uploadProgress={uploadProgress}
              uploading={submitting}
            />

            {existingResumes.length > 0 && (
              <div className="mt-4 pt-3 border-top">
                <label className="form-label small fw-semibold">
                  Or Re-Analyze a Previously Uploaded Resume
                </label>
                <select
                  className="form-select mb-2"
                  value={selectedExistingId}
                  onChange={(e) => {
                    setSelectedExistingId(e.target.value);
                    if (e.target.value) setFile(null);
                  }}
                >
                  <option value="">-- Choose an uploaded CV --</option>
                  {existingResumes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.original_filename} ({r.file_type.toUpperCase()}, {formatFileSize(r.file_size_bytes)}) — {formatDate(r.created_at)}
                    </option>
                  ))}
                </select>
                {selectedExistingId && (
                  <button
                    type="button"
                    className="btn btn-sm btn-outline-danger d-inline-flex align-items-center gap-1"
                    onClick={() => handleDeleteResume(Number(selectedExistingId))}
                  >
                    <FiTrash2 size={14} /> Delete Selected CV
                  </button>
                )}
              </div>
            )}

            <div className="mt-auto pt-4">
              <button
                type="submit"
                className="btn cp-btn-primary w-100 py-2 d-flex align-items-center justify-content-center gap-2"
                disabled={submitting}
              >
                <FiCpu size={18} />
                <span>
                  {submitting
                    ? "Extracting & Analyzing Every Section..."
                    : "Analyze Resume & Predict Readiness"}
                </span>
              </button>
            </div>
          </div>
        </div>
      </form>
    </SidebarLayout>
  );
}
