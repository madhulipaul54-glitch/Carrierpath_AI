export function formatFileSize(bytes) {
  if (!bytes && bytes !== 0) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function formatDate(isoString) {
  if (!isoString) return "—";
  return new Date(isoString).toLocaleDateString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatDateTime(isoString) {
  if (!isoString) return "—";
  return new Date(isoString).toLocaleString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function getScoreColor(score) {
  if (score >= 85) return "#16a34a";
  if (score >= 70) return "#7c3aed";
  if (score >= 50) return "#d97706";
  return "#dc2626";
}

export function getReadinessBadgeClass(category) {
  if (category === "High Potential") return "cp-pill cp-pill-success";
  if (category === "Moderate Potential") return "cp-pill cp-pill-warning";
  return "cp-pill cp-pill-danger";
}

export function extractApiError(error, fallback = "Something went wrong. Please try again.") {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((d) => d.msg || String(d)).join(", ");
  }
  return error?.message || fallback;
}
