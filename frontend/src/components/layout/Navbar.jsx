import { Link } from "react-router-dom";
import { FiCompass } from "react-icons/fi";
import { useAuth } from "../../hooks/useAuth";

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuth();

  return (
    <nav className="navbar navbar-expand-lg bg-white border-bottom sticky-top py-3">
      <div className="container">
        <Link className="navbar-brand d-flex align-items-center gap-2 fw-bold" to="/">
          <span
            className="d-inline-flex align-items-center justify-content-center rounded-3 text-white"
            style={{
              width: 36,
              height: 36,
              background: "linear-gradient(135deg, #0b1530, #6d28d9)",
            }}
          >
            <FiCompass size={20} />
          </span>
          <span style={{ color: "#0b1530" }}>CareerPath</span>
          <span style={{ color: "#6d28d9" }}>AI</span>
        </Link>

        <div className="d-flex align-items-center gap-3 ms-auto">
          {isAuthenticated ? (
            <>
              <span className="text-muted small d-none d-md-inline">
                Signed in as <strong>{user?.full_name}</strong>
              </span>
              <Link className="btn cp-btn-primary btn-sm" to="/dashboard">
                Dashboard
              </Link>
              <button className="btn btn-outline-secondary btn-sm" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link className="btn btn-outline-dark btn-sm px-3" to="/login">
                Login
              </Link>
              <Link className="btn cp-btn-primary btn-sm px-3" to="/register">
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
