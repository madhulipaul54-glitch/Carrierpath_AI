import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { FiLock, FiMail } from "react-icons/fi";
import Navbar from "../components/layout/Navbar";
import ErrorAlert from "../components/common/ErrorAlert";
import { useAuth } from "../hooks/useAuth";
import { extractApiError } from "../utils/formatters";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTo = location.state?.from?.pathname || "/dashboard";

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(extractApiError(err, "Login failed. Please check your credentials."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-vh-100 d-flex flex-column" style={{ backgroundColor: "#f4f6fb" }}>
      <Navbar />
      <div className="container flex-grow-1 d-flex align-items-center justify-content-center py-5">
        <div className="cp-card p-4 p-md-5 w-100" style={{ maxWidth: 460 }}>
          <h2 className="fw-bold mb-1" style={{ color: "#0b1530" }}>
            Welcome Back
          </h2>
          <p className="text-muted small mb-4">
            Sign in to access your CareerPath AI dashboard and resume reports.
          </p>

          <ErrorAlert message={error} onDismiss={() => setError("")} />

          <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
            <div>
              <label className="form-label small fw-semibold">Email Address</label>
              <div className="input-group">
                <span className="input-group-text bg-light">
                  <FiMail />
                </span>
                <input
                  type="email"
                  className="form-control"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div>
              <label className="form-label small fw-semibold">Password</label>
              <div className="input-group">
                <span className="input-group-text bg-light">
                  <FiLock />
                </span>
                <input
                  type="password"
                  className="form-control"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
              </div>
            </div>

            <button type="submit" className="btn cp-btn-primary w-100 mt-2" disabled={loading}>
              {loading ? "Signing In..." : "Sign In"}
            </button>
          </form>

          <div className="text-center small text-muted mt-4">
            Don&apos;t have an account?{" "}
            <Link to="/register" className="fw-semibold" style={{ color: "#6d28d9" }}>
              Create one
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
