import { FiBriefcase, FiCheck } from "react-icons/fi";

export default function JobRoleSelector({
  roles,
  selectedRole,
  onSelectRole,
  customRoleTitle,
  onCustomRoleChange,
  jobDescriptionText,
  onJobDescriptionChange,
}) {
  return (
    <div className="d-flex flex-column gap-4">
      <div>
        <label className="form-label fw-semibold" style={{ color: "#0b1530" }}>
          Select a Target Job Role
        </label>
        <div className="row g-3">
          {roles.map((role) => {
            const isSelected = selectedRole?.id === role.id;
            return (
              <div className="col-md-6 col-xl-4" key={role.id}>
                <button
                  type="button"
                  onClick={() => {
                    onSelectRole(role);
                    onCustomRoleChange("");
                  }}
                  className={`w-100 text-start p-3 rounded-3 border h-100 transition ${
                    isSelected ? "border-2 shadow-sm" : "bg-white"
                  }`}
                  style={{
                    borderColor: isSelected ? "#6d28d9" : "#e2e8f0",
                    backgroundColor: isSelected ? "#f5f3ff" : "#ffffff",
                  }}
                >
                  <div className="d-flex justify-content-between align-items-start mb-2">
                    <span className="fw-bold d-flex align-items-center gap-2" style={{ color: "#0b1530" }}>
                      <FiBriefcase size={16} style={{ color: "#6d28d9" }} />
                      {role.title}
                    </span>
                    {isSelected && (
                      <span
                        className="rounded-circle d-inline-flex align-items-center justify-content-center text-white"
                        style={{ width: 22, height: 22, backgroundColor: "#6d28d9" }}
                      >
                        <FiCheck size={13} />
                      </span>
                    )}
                  </div>
                  <div className="text-muted small mb-2">{role.category}</div>
                  <div className="d-flex flex-wrap gap-1">
                    {(role.required_skills || []).slice(0, 4).map((skill) => (
                      <span
                        key={skill}
                        className="badge bg-light text-dark border fw-normal"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </button>
              </div>
            );
          })}
        </div>
      </div>

      <div className="row g-3">
        <div className="col-md-6">
          <label className="form-label fw-semibold" style={{ color: "#0b1530" }}>
            Or Enter Custom Job Role Title (Optional)
          </label>
          <input
            type="text"
            className="form-control"
            placeholder="e.g., Cloud Security Engineer, DevOps Engineer"
            value={customRoleTitle}
            onChange={(e) => onCustomRoleChange(e.target.value)}
          />
          <div className="form-text">
            Overrides the selected role title while optionally inheriting its skill baseline.
          </div>
        </div>
      </div>

      <div>
        <label className="form-label fw-semibold" style={{ color: "#0b1530" }}>
          Paste Job Description (Optional — Recommended for Higher Accuracy)
        </label>
        <textarea
          className="form-control"
          rows={5}
          placeholder="Paste the actual job description requirements, responsibilities, and preferred tools here..."
          value={jobDescriptionText}
          onChange={(e) => onJobDescriptionChange(e.target.value)}
        />
      </div>
    </div>
  );
}
