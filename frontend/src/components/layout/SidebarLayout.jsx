import { NavLink, useNavigate } from "react-router-dom";
import {
  FiActivity,
  FiAward,
  FiBarChart2,
  FiBriefcase,
  FiClock,
  FiCompass,
  FiFileText,
  FiHome,
  FiLayers,
  FiLogOut,
  FiTarget,
  FiUploadCloud,
  FiUser,
} from "react-icons/fi";
import { useAuth } from "../../hooks/useAuth";
import { useAnalysis } from "../../hooks/useAnalysis";

export default function SidebarLayout({ title, subtitle, children }) {
  const { user, logout } = useAuth();
  const { currentAnalysis } = useAnalysis();
  const navigate = useNavigate();

  const analysisId = currentAnalysis?.id;

  const navItems = [
    { to: "/dashboard", label: "Dashboard", icon: <FiHome size={18} /> },
    { to: "/job-roles", label: "Job Role Selection", icon: <FiBriefcase size={18} /> },
    { to: "/upload", label: "Resume Upload", icon: <FiUploadCloud size={18} /> },
    {
      to: analysisId ? `/analysis/${analysisId}` : "/analysis",
      label: "Section Analysis",
      icon: <FiFileText size={18} />,
    },
    {
      to: analysisId ? `/ats-results/${analysisId}` : "/ats-results",
      label: "ATS Score Results",
      icon: <FiBarChart2 size={18} />,
    },
    {
      to: analysisId ? `/job-readiness/${analysisId}` : "/job-readiness",
      label: "Job Readiness",
      icon: <FiActivity size={18} />,
    },
    {
      to: analysisId ? `/skill-gap/${analysisId}` : "/skill-gap",
      label: "Skill Gap Analysis",
      icon: <FiTarget size={18} />,
    },
    {
      to: analysisId ? `/recommendations/${analysisId}` : "/recommendations",
      label: "Recommendations",
      icon: <FiAward size={18} />,
    },
    { to: "/history", label: "Analysis History", icon: <FiClock size={18} /> },
    { to: "/profile", label: "Profile", icon: <FiUser size={18} /> },
  ];

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="d-flex flex-column flex-lg-row min-vh-100">
      <aside className="cp-sidebar d-flex flex-column p-3">
        <div className="d-flex align-items-center gap-2 px-2 py-3 mb-2 border-bottom border-secondary border-opacity-25">
          <span
            className="d-inline-flex align-items-center justify-content-center rounded-3 text-white"
            style={{
              width: 38,
              height: 38,
              background: "linear-gradient(135deg, #7c3aed, #4c1d95)",
            }}
          >
            <FiCompass size={20} />
          </span>
          <div>
            <div className="fw-bold text-white fs-5 lh-1">CareerPath AI</div>
            <small className="text-secondary" style={{ fontSize: "0.73rem" }}>
              Resume & Readiness Suite
            </small>
          </div>
        </div>

        <nav className="d-flex flex-column gap-1 flex-grow-1 mt-2">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `cp-nav-link ${isActive ? "active" : ""}`}
            >
              {item.icon}
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="pt-3 mt-3 border-top border-secondary border-opacity-25">
          <div className="d-flex align-items-center gap-2 px-2 mb-3">
            <div
              className="rounded-circle d-flex align-items-center justify-content-center fw-bold text-white"
              style={{ width: 36, height: 36, backgroundColor: "#6d28d9" }}
            >
              {(user?.full_name || "U").charAt(0).toUpperCase()}
            </div>
            <div className="overflow-hidden">
              <div className="text-white small fw-semibold text-truncate">
                {user?.full_name || "User"}
              </div>
              <div className="text-secondary text-truncate" style={{ fontSize: "0.75rem" }}>
                {user?.email}
              </div>
            </div>
          </div>

          <button
            onClick={handleLogout}
            className="btn btn-outline-light btn-sm w-100 d-flex align-items-center justify-content-center gap-2"
          >
            <FiLogOut size={15} />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      <main className="flex-grow-1 d-flex flex-column">
        <header className="bg-white border-bottom px-4 py-3 d-flex flex-wrap align-items-center justify-content-between gap-2">
          <div>
            <h1 className="h4 fw-bold mb-0" style={{ color: "#0b1530" }}>
              {title}
            </h1>
            {subtitle && <p className="text-muted small mb-0 mt-1">{subtitle}</p>}
          </div>
          {currentAnalysis && (
            <div className="d-flex align-items-center gap-2">
              <span className="cp-pill cp-pill-purple">
                <FiLayers size={14} />
                Active: {currentAnalysis.target_role_title} ({currentAnalysis.ats_score}%)
              </span>
            </div>
          )}
        </header>

        <div className="p-4 flex-grow-1">{children}</div>
      </main>
    </div>
  );
}
