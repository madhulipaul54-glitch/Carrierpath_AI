import api from "./api";

export const resumeService = {
  async uploadResume(file, onUploadProgress) {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await api.post("/resumes/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress,
    });
    return data;
  },
  async listResumes() {
    const { data } = await api.get("/resumes");
    return data;
  },
  async getResume(resumeId) {
    const { data } = await api.get(`/resumes/${resumeId}`);
    return data;
  },
  async deleteResume(resumeId) {
    await api.delete(`/resumes/${resumeId}`);
  },
};
