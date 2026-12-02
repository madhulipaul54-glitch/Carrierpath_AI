import { useRef, useState } from "react";
import { FiCheckCircle, FiFile, FiUploadCloud, FiX } from "react-icons/fi";
import { formatFileSize } from "../../utils/formatters";

const ALLOWED_EXTENSIONS = [".pdf", ".docx", ".txt", ".jpg", ".jpeg"];
const MAX_BYTES = 10 * 1024 * 1024;

export default function FileUploadDropzone({
  selectedFile,
  onFileSelect,
  onValidationError,
  uploadProgress = 0,
  uploading = false,
}) {
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef(null);

  const validateAndEmit = (file) => {
    if (!file) return;
    const ext = "." + file.name.split(".").pop().toLowerCase();
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      onValidationError(
        `Unsupported format (${ext}). Please upload PDF, DOCX, TXT, JPG, or JPEG.`
      );
      return;
    }
    if (file.size === 0) {
      onValidationError("Selected file is empty.");
      return;
    }
    if (file.size > MAX_BYTES) {
      onValidationError("File exceeds the 10 MB size limit.");
      return;
    }
    onValidationError("");
    onFileSelect(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndEmit(e.dataTransfer.files[0]);
    }
  };

  return (
    <div>
      <div
        className={`cp-dropzone ${dragActive ? "drag-active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragActive(true);
        }}
        onDragLeave={() => setDragActive(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          className="d-none"
          accept=".pdf,.docx,.txt,.jpg,.jpeg"
          onChange={(e) => validateAndEmit(e.target.files?.[0])}
        />
        <div
          className="mx-auto mb-3 rounded-circle d-flex align-items-center justify-content-center"
          style={{
            width: 64,
            height: 64,
            backgroundColor: "#ede9fe",
            color: "#6d28d9",
          }}
        >
          <FiUploadCloud size={30} />
        </div>
        <h5 className="fw-bold mb-1" style={{ color: "#0b1530" }}>
          Drag & drop your resume here
        </h5>
        <p className="text-muted small mb-2">
          or click to browse from your computer
        </p>
        <div className="d-flex justify-content-center flex-wrap gap-2 mt-2">
          {["PDF", "DOCX", "TXT", "JPG / JPEG (OCR)"].map((fmt) => (
            <span key={fmt} className="cp-pill cp-pill-purple">
              {fmt}
            </span>
          ))}
        </div>
        <div className="text-muted mt-2" style={{ fontSize: "0.78rem" }}>
          Maximum file size: 10 MB
        </div>
      </div>

      {selectedFile && (
        <div className="mt-3 p-3 rounded-3 border bg-white d-flex align-items-center justify-content-between gap-3">
          <div className="d-flex align-items-center gap-3 overflow-hidden">
            <FiFile size={22} className="text-primary flex-shrink-0" />
            <div className="overflow-hidden">
              <div className="fw-semibold text-truncate">{selectedFile.name}</div>
              <div className="text-muted small">
                {formatFileSize(selectedFile.size)}
              </div>
            </div>
          </div>
          {!uploading && (
            <button
              type="button"
              className="btn btn-sm btn-outline-secondary"
              onClick={() => onFileSelect(null)}
              title="Remove file"
            >
              <FiX />
            </button>
          )}
        </div>
      )}

      {uploading && (
        <div className="mt-3">
          <div className="d-flex justify-content-between small fw-medium mb-1">
            <span>Uploading & extracting resume content...</span>
            <span>{uploadProgress}%</span>
          </div>
          <div className="progress" style={{ height: 8 }}>
            <div
              className="progress-bar progress-bar-striped progress-bar-animated"
              style={{
                width: `${uploadProgress}%`,
                backgroundColor: "#6d28d9",
              }}
            />
          </div>
        </div>
      )}

      {!uploading && selectedFile && uploadProgress === 100 && (
        <div className="mt-2 small text-success d-flex align-items-center gap-1">
          <FiCheckCircle />
          <span>Ready for analysis</span>
        </div>
      )}
    </div>
  );
}
