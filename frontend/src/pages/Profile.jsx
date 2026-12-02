import { useEffect, useState } from "react";
import { FiSave } from "react-icons/fi";
import SidebarLayout from "../components/layout/SidebarLayout";
import ErrorAlert from "../components/common/ErrorAlert";
import { useAuth } from "../hooks/useAuth";
import { authService } from "../services/authService";
import { extractApiError } from "../utils/formatters";

export default function Profile() {
  const { user, setUser } = useAuth();
  const [form, setForm] = useState({
    full_name: "",
    headline: "",
    target_role: "",
    experience_level: "Fresher / Entry Level",
    years_of_experience: 0,
    phone: "",
    location: "",
    linkedin_url: "",
    github_url: "",
    bio: "",
  });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    if (user) {
      const p = user.profile || {};
      setForm({
        full_name: user.full_name || "",
        headline: p.headline || "",
        target_role: p.target_role || "",
        experience_level: p.experience_level || "Fresher / Entry Level",
        years_of_experience: p.years_of_experience ?? 0,
        phone: p.phone || "",
        location: p.location || "",
        linkedin_url: p.linkedin_url || "",
        github_url: p.github_url || "",
        bio: p.bio || "",
      });
    }
  }, [user]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: name === "years_of_experience" ? Number(value) : value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setSaving(true);
    try {
      const updated = await authService.updateProfile(form);
      setUser(updated);
      setSuccess("Profile updated successfully.");
    } catch (err) {
      setError(extractApiError(err, "Unable to update profile."));
    } finally {
      setSaving(false);
    }
  };

  return (
    <SidebarLayout
      title="Candidate Profile"
      subtitle="Manage your personal career preferences, target job role, and portfolio links."
    >
      <ErrorAlert message={error} onDismiss={() => setError("")} />
      {success && <div className="alert alert-success">{success}</div>}

      <div className="cp-card p-4" style={{ maxWidth: 850 }}>
        <form onSubmit={handleSubmit} className="row g-3">
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Full Name</label>
            <input
              type="text"
              name="full_name"
              className="form-control"
              value={form.full_name}
              onChange={handleChange}
              required
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Email</label>
            <input type="email" className="form-control" value={user?.email || ""} disabled />
          </div>

          <div className="col-md-6">
            <label className="form-label small fw-semibold">Professional Headline</label>
            <input
              type="text"
              name="headline"
              className="form-control"
              placeholder="e.g., Computer Science Graduate | Python & React"
              value={form.headline}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Preferred Target Role</label>
            <input
              type="text"
              name="target_role"
              className="form-control"
              placeholder="e.g., Python Developer"
              value={form.target_role}
              onChange={handleChange}
            />
          </div>

          <div className="col-md-6">
            <label className="form-label small fw-semibold">Experience Level</label>
            <select
              name="experience_level"
              className="form-select"
              value={form.experience_level}
              onChange={handleChange}
            >
              <option value="Fresher / Entry Level">Fresher / Entry Level</option>
              <option value="Junior (1-2 years)">Junior (1-2 years)</option>
              <option value="Mid-Level (3-5 years)">Mid-Level (3-5 years)</option>
              <option value="Senior (5+ years)">Senior (5+ years)</option>
            </select>
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Years of Experience</label>
            <input
              type="number"
              name="years_of_experience"
              min="0"
              max="50"
              step="0.5"
              className="form-control"
              value={form.years_of_experience}
              onChange={handleChange}
            />
          </div>

          <div className="col-md-6">
            <label className="form-label small fw-semibold">Phone</label>
            <input
              type="text"
              name="phone"
              className="form-control"
              value={form.phone}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">Location</label>
            <input
              type="text"
              name="location"
              className="form-control"
              value={form.location}
              onChange={handleChange}
            />
          </div>

          <div className="col-md-6">
            <label className="form-label small fw-semibold">LinkedIn URL</label>
            <input
              type="url"
              name="linkedin_url"
              className="form-control"
              placeholder="https://linkedin.com/in/..."
              value={form.linkedin_url}
              onChange={handleChange}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small fw-semibold">GitHub URL</label>
            <input
              type="url"
              name="github_url"
              className="form-control"
              placeholder="https://github.com/..."
              value={form.github_url}
              onChange={handleChange}
            />
          </div>

          <div className="col-12">
            <label className="form-label small fw-semibold">Career Bio</label>
            <textarea
              name="bio"
              rows={3}
              className="form-control"
              value={form.bio}
              onChange={handleChange}
            />
          </div>

          <div className="col-12 pt-2">
            <button
              type="submit"
              className="btn cp-btn-primary d-inline-flex align-items-center gap-2"
              disabled={saving}
            >
              <FiSave />
              <span>{saving ? "Saving..." : "Save Profile"}</span>
            </button>
          </div>
        </form>
      </div>
    </SidebarLayout>
  );
}
