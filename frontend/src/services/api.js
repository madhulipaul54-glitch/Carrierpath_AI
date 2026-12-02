import axios from "axios";

function resolveDefaultApiBaseUrl() {
  if (typeof window !== "undefined" && window.location?.hostname) {
    return `${window.location.protocol}//${window.location.hostname}:8000/api/v1`;
  }
  return "http://127.0.0.1:8000/api/v1";
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.trim() || resolveDefaultApiBaseUrl();

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("cp_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      const currentPath = window.location.pathname;
      if (!["/login", "/register", "/"].includes(currentPath)) {
        localStorage.removeItem("cp_token");
      }
    }
    return Promise.reject(error);
  }
);

export default api;
