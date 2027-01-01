import axios, { AxiosError } from "axios";

const api = axios.create({
  baseURL: "/api",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

const authApi = axios.create({
  baseURL: "/api",
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
  },
});

const AUTH_PATHS = ["/auth/refresh", "/auth/logout"];

type RetryConfig = {
  _retry?: boolean;
  _startedAt?: number;
};

type ErrorDetail = {
  code?: string;
  message?: string;
};

function getErrorCode(error: unknown): string | undefined {
  if (!axios.isAxiosError(error)) return undefined;

  const detail = (error.response?.data as { detail?: unknown } | undefined)
    ?.detail;

  if (detail && typeof detail === "object" && "code" in detail) {
    const code = (detail as ErrorDetail).code;
    return typeof code === "string" ? code : undefined;
  }

  return undefined;
}

let refreshPromise: Promise<void> | null = null;
let endSessionPromise: Promise<void> | null = null;
let sessionEnded = false;
let lastRefreshAt = 0;

function isAuthRequest(url?: string) {
  if (!url) return false;

  const path = `/${url.split(/[?#]/)[0]}`
    .replace(/\/+/g, "/")
    .replace(/\/$/, "");

  return AUTH_PATHS.some(
    (authPath) => path === authPath || path.endsWith(authPath),
  );
}

function refreshSession() {
  refreshPromise ??= (async () => {
    try {
      await authApi.post("/auth/refresh");
      lastRefreshAt = Date.now();
    } finally {
      refreshPromise = null;
    }
  })();
  return refreshPromise;
}

function endSession() {
  if (endSessionPromise) return endSessionPromise;

  // Latch the session as ended before awaiting logout so any other in-flight
  // 401s reject immediately instead of starting another refresh cycle.
  sessionEnded = true;

  endSessionPromise = (async () => {
    try {
      // Logout is best-effort and must never hang the redirect.
      await Promise.race([
        authApi.post("/auth/logout"),
        new Promise((resolve) => window.setTimeout(resolve, 1500)),
      ]);
    } catch {
      // Ignore logout errors — still send the user to the login page.
    } finally {
      if (window.location.pathname !== "/login") {
        window.location.replace("/login");
      }
    }
  })();

  return endSessionPromise;
}

api.interceptors.request.use((config) => {
  (config as typeof config & RetryConfig)._startedAt = Date.now();
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as typeof error.config & RetryConfig;

    if (
      error.response?.status !== 401 ||
      !originalRequest ||
      isAuthRequest(originalRequest.url)
    ) {
      return Promise.reject(error);
    }

    // Session is already being torn down — don't start another cycle.
    if (sessionEnded) {
      return Promise.reject(error);
    }

    const errorCode = getErrorCode(error);

    // Refresh token is expired — refreshing cannot help, end the session.
    if (errorCode === "REFRESH_TOKEN_EXPIRED") {
      await endSession();
      return Promise.reject(error);
    }

    // Already retried once — the session is no longer recoverable.
    if (originalRequest._retry) {
      await endSession();
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    // The request was sent before the latest successful refresh, so its 401
    // is stale: retry it with the fresh cookies instead of refreshing again.
    if (lastRefreshAt > (originalRequest._startedAt ?? 0)) {
      return api(originalRequest);
    }

    try {
      await refreshSession();
      return api(originalRequest);
    } catch (refreshError) {
      if (
        getErrorCode(refreshError) === "REFRESH_TOKEN_EXPIRED" ||
        (axios.isAxiosError(refreshError) &&
          refreshError.response?.status === 401)
      ) {
        await endSession();
      }

      return Promise.reject(refreshError);
    }
  },
);

export default api;
