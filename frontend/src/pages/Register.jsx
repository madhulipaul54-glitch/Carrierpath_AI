import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { FiLock, FiMail, FiUser } from "react-icons/fi";
import Navbar from "../components/layout/Navbar";
import ErrorAlert from "../components/common/ErrorAlert";
import { useAuth } from "../hooks/useAuth";
import { extractApiError } from "../utils/formatters";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    setLoading(true);
    try {
      await register(fullName, email, password);
      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(extractApiError(err, "Registration failed. Please verify your details."));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-vh-100 d-flex flex-column" style={{ backgroundColor: "#f4f6fb" }}>
      <Navbar />
      <div className="container flex-grow-1 d-flex align-items-center justify-content-center py-5">
        <div className="cp-card p-4 p-md-5 w-100" style={{ maxWidth: 480 }}>
          <h2 className="fw-bold mb-1" style={{ color: "#0b1530" }}>
            Create Your Account
          </h2>
          <p className="text-muted small mb-4">
            Start analyzing resumes and tracking your readiness across job roles.
          </p>

          <ErrorAlert message={error} onDismiss={() => setError("")} />

          <form onSubmit={handleSubmit} className="d-flex flex-column gap-3">
            <div>
              <label className="form-label small fw-semibold">Full Name</label>
              <div className="input-group">
                <span className="input-group-text bg-light">
                  <FiUser />
                </span>
                <input
                  type="text"
                  className="form-control"
                  placeholder="Jane Doe"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  required
                />
              </div>
            </div>

            <div>
              <label className="form-label small fw-semibold">Email Address</label>
              <div className="input-group">
                <span className="input-group-text bg-light">
                  <FiMail />
                </span>
                <input
                  type="email"
                  className="form-control"
                  placeholder="jane@example.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />
              </div>
            </div>

            <div>
              <label className="form-label small fw-semibold">Password (min 8 chars)</label>
              <div className="input-group">
                <span className="input-group-text bg-light">
                  <FiLock />
                </span>
                <input
                  type="password"
                  className="form-control"
                  placeholder="Create a strong password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  minLength={8}
                />
              </div>
            </div>

            <button type="submit" className="btn cp-btn-primary w-100 mt-2" disabled={loading}>
              {loading ? "Creating Account..." : "Create Account"}
            </button>
          </form>

          <div className="text-center small text-muted mt-4">
            Already registered?{" "}
            <Link to="/login" className="fw-semibold" style={{ color: "#6d28d9" }}>
              Sign in here
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
