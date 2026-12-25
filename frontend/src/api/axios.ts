import axios, { AxiosError } from "axios";

const api = axios.create({
  baseURL: "/api",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as typeof error.config & {
      _retry?: boolean;
    };
    const isRefreshCall = originalRequest?.url === "/auth/refresh";

    if (error?.response?.status === 401 && originalRequest && !isRefreshCall) {
      if (originalRequest._retry) {
        window.location.replace("/login");
        return Promise.reject(error);
      }
      originalRequest._retry = true;
      try {
        await api.post("/auth/refresh");
        return api(originalRequest);
      } catch (refreshError) {
        window.location.replace("/login");
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  },
);

export default api;
