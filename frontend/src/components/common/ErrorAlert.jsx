import { FiAlertCircle } from "react-icons/fi";

export default function ErrorAlert({ message, onDismiss }) {
  if (!message) return null;
  return (
    <div className="alert alert-danger d-flex align-items-center justify-content-between rounded-3" role="alert">
      <div className="d-flex align-items-center gap-2">
        <FiAlertCircle size={18} />
        <span>{message}</span>
      </div>
      {onDismiss && (
        <button type="button" className="btn-close" aria-label="Close" onClick={onDismiss} />
      )}
    </div>
  );
}
