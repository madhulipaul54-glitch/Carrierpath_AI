import api from "./api";

export const analysisService = {
  async getJobRoles() {
    const { data } = await api.get("/jobs/roles");
    return data;
  },
  async createJobDescription(payload) {
    const { data } = await api.post("/jobs/description", payload);
    return data;
  },
  async analyzeResume(payload) {
    const { data } = await api.post("/analysis/analyze", payload);
    return data;
  },
  async getAnalysis(analysisId) {
    const { data } = await api.get(`/analysis/${analysisId}`);
    return data;
  },
  async getHistory() {
    const { data } = await api.get("/analysis/history");
    return data;
  },
  async getDashboardStats() {
    const { data } = await api.get("/analysis/dashboard");
    return data;
  },
  async downloadReport(analysisId) {
    const response = await api.get(`/reports/${analysisId}/download`, {
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(new Blob([response.data], { type: "application/pdf" }));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `CareerPath_AI_Report_${analysisId}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  },
};
