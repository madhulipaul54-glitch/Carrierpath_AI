import api from "./api";

export const authService = {
  async register(payload) {
    const { data } = await api.post("/auth/register", payload);
    return data;
  },
  async login(payload) {
    const { data } = await api.post("/auth/login", payload);
    return data;
  },
  async logout() {
    try {
      await api.post("/auth/logout");
    } catch {
      // Ignore network errors on stateless logout
    }
  },
  async getMe() {
    const { data } = await api.get("/auth/me");
    return data;
  },
  async updateProfile(payload) {
    const { data } = await api.put("/users/profile", payload);
    return data;
  },
};
