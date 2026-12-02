import { Link } from "react-router-dom";
import {
  FiActivity,
  FiArrowRight,
  FiAward,
  FiCheckCircle,
  FiCpu,
  FiFileText,
  FiTarget,
  FiUploadCloud,
} from "react-icons/fi";
import Navbar from "../components/layout/Navbar";
import { useAuth } from "../hooks/useAuth";

export default function Home() {
  const { isAuthenticated } = useAuth();

  const features = [
    {
      icon: <FiUploadCloud size={24} />,
      title: "Multi-Format Resume Parsing & OCR",
      desc: "Upload PDF, DOCX, TXT, or JPG/JPEG resumes. Powered by PyMuPDF, python-docx, Pillow, and Tesseract OCR.",
    },
    {
      icon: <FiFileText size={24} />,
      title: "14-Section Resume Inspection",
      desc: "Evaluates Contact, Summary, Objective, Skills, Work/Internships, Projects, Education, Certifications, Formatting & Grammar.",
    },
    {
      icon: <FiCpu size={24} />,
      title: "Transparent ATS Compatibility Score",
      desc: "Weighted NLP + TF-IDF Cosine Similarity scoring across 7 clear categories with matched & missing keyword breakdown.",
    },
    {
      icon: <FiActivity size={24} />,
      title: "Job Readiness & Skill Gap Engine",
      desc: "Identifies High, Moderate, or Low readiness potential, missing technical skills, and downloadable PDF reports.",
    },
  ];

  return (
    <div className="min-vh-100 d-flex flex-column bg-white">
      <Navbar />

      <section className="cp-hero-gradient py-5">
        <div className="container py-4">
          <div className="row align-items-center g-5">
            <div className="col-lg-7">
              <span className="cp-pill cp-pill-purple mb-3">
                AI-Powered Resume & Readiness Platform
              </span>
              <h1 className="display-5 fw-bold mb-3">
                Know If Your Resume Will Get Shortlisted Before You Apply
              </h1>
              <p className="lead text-light opacity-75 mb-4">
                Select your target job role, upload your resume in PDF, DOCX, TXT, or JPG format,
                and get an instant 14-section evaluation, estimated ATS compatibility score, skill
                gap roadmap, and downloadable PDF report.
              </p>
              <div className="d-flex flex-wrap gap-3">
                <Link
                  to={isAuthenticated ? "/upload" : "/register"}
                  className="btn btn-light btn-lg fw-semibold px-4 d-inline-flex align-items-center gap-2"
                  style={{ color: "#0b1530" }}
                >
                  <span>{isAuthenticated ? "Analyze My Resume" : "Start Free Analysis"}</span>
                  <FiArrowRight />
                </Link>
                <Link
                  to={isAuthenticated ? "/dashboard" : "/login"}
                  className="btn btn-outline-light btn-lg px-4"
                >
                  {isAuthenticated ? "Open Dashboard" : "Sign In"}
                </Link>
              </div>
              <div className="d-flex flex-wrap gap-4 mt-4 pt-2 small text-light opacity-75">
                <span className="d-flex align-items-center gap-1">
                  <FiCheckCircle /> PDF, DOCX, TXT & JPG OCR
                </span>
                <span className="d-flex align-items-center gap-1">
                  <FiCheckCircle /> 14-Section Deep Check
                </span>
                <span className="d-flex align-items-center gap-1">
                  <FiCheckCircle /> Instant PDF Report
                </span>
              </div>
            </div>

            <div className="col-lg-5">
              <div className="cp-card p-4 text-dark">
                <div className="d-flex justify-content-between align-items-center mb-3">
                  <div>
                    <small className="text-muted fw-semibold">TARGET ROLE PREVIEW</small>
                    <h5 className="fw-bold mb-0" style={{ color: "#0b1530" }}>
                      Python Developer
                    </h5>
                  </div>
                  <span className="cp-pill cp-pill-success">High Potential</span>
                </div>
                <div className="p-3 rounded-3 mb-3" style={{ backgroundColor: "#f8fafc" }}>
                  <div className="d-flex justify-content-between mb-1 small fw-semibold">
                    <span>Estimated ATS Score</span>
                    <span style={{ color: "#6d28d9" }}>86 / 100</span>
                  </div>
                  <div className="progress" style={{ height: 10 }}>
                    <div
                      className="progress-bar"
                      style={{ width: "86%", backgroundColor: "#6d28d9" }}
                    />
                  </div>
                </div>
                <div className="small fw-semibold text-muted mb-2">SKILL ALIGNMENT</div>
                <div className="d-flex flex-wrap gap-2 mb-3">
                  <span className="cp-pill cp-pill-success">Python</span>
                  <span className="cp-pill cp-pill-success">FastAPI</span>
                  <span className="cp-pill cp-pill-success">MySQL</span>
                  <span className="cp-pill cp-pill-danger">Missing: Docker</span>
                </div>
                <div className="border-top pt-3 small text-muted d-flex align-items-center gap-2">
                  <FiTarget className="text-primary" />
                  <span>Transparent NLP + TF-IDF scoring built for real job readiness.</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="py-5 bg-light flex-grow-1">
        <div className="container py-3">
          <div className="text-center mb-5">
            <h2 className="fw-bold" style={{ color: "#0b1530" }}>
              Everything You Need to Optimize Your Resume
            </h2>
            <p className="text-muted">
              Built with FastAPI, React, NLP, Scikit-learn TF-IDF, and automated PDF reporting.
            </p>
          </div>
          <div className="row g-4">
            {features.map((f, idx) => (
              <div className="col-md-6 col-lg-3" key={idx}>
                <div className="cp-card p-4 h-100">
                  <div
                    className="rounded-3 d-inline-flex align-items-center justify-content-center mb-3"
                    style={{
                      width: 48,
                      height: 48,
                      backgroundColor: "#ede9fe",
                      color: "#6d28d9",
                    }}
                  >
                    {f.icon}
                  </div>
                  <h5 className="fw-bold mb-2" style={{ color: "#0b1530" }}>
                    {f.title}
                  </h5>
                  <p className="text-muted small mb-0">{f.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <footer className="py-4 border-top bg-white">
        <div className="container d-flex flex-wrap justify-content-between align-items-center small text-muted">
          <span className="d-flex align-items-center gap-2">
            <FiAward style={{ color: "#6d28d9" }} />
            <strong>CareerPath AI</strong> — AI-Powered Resume Analyzer & Job Readiness System
          </span>
          <span>Estimated ATS compatibility scores are for preparation guidance only.</span>
        </div>
      </footer>
    </div>
  );
}
