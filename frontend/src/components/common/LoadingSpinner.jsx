export default function LoadingSpinner({ fullScreen = false, text = "Loading..." }) {
  return (
    <div
      className={`d-flex flex-column align-items-center justify-content-center ${
        fullScreen ? "min-vh-100" : "py-5"
      }`}
    >
      <div
        className="spinner-border"
        style={{ width: "2.5rem", height: "2.5rem", color: "#6d28d9" }}
        role="status"
      >
        <span className="visually-hidden">{text}</span>
      </div>
      {text && <p className="mt-3 text-muted fw-medium mb-0">{text}</p>}
    </div>
  );
}
