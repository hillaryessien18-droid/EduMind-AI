import axios, { AxiosError, type InternalAxiosRequestConfig } from "axios";

export const API_URL = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://localhost:8000/api";

const ACCESS = "edumind.access";
const REFRESH = "edumind.refresh";

export const tokens = {
  get access() { return localStorage.getItem(ACCESS); },
  get refresh() { return localStorage.getItem(REFRESH); },
  set(access: string, refresh?: string) {
    localStorage.setItem(ACCESS, access);
    if (refresh) localStorage.setItem(REFRESH, refresh);
  },
  clear() {
    localStorage.removeItem(ACCESS);
    localStorage.removeItem(REFRESH);
  },
};

export const api = axios.create({ baseURL: API_URL, timeout: 20000 });

api.interceptors.request.use((config) => {
  const token = tokens.access;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing: Promise<string | null> | null = null;

export async function refreshAccessToken(): Promise<string | null> {
  if (!tokens.refresh) return null;
  refreshing ??= axios
    .post(`${API_URL}/auth/refresh/`, { refresh: tokens.refresh })
    .then((res) => {
      tokens.set(res.data.access, res.data.refresh);
      return res.data.access as string;
    })
    .catch(() => {
      tokens.clear();
      return null;
    })
    .finally(() => { refreshing = null; });
  return refreshing;
}

api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
    if (error.response?.status === 401 && original && !original._retry && tokens.refresh) {
      original._retry = true;
      const access = await refreshAccessToken();
      if (access) {
        original.headers.Authorization = `Bearer ${access}`;
        return api(original);
      }
      window.dispatchEvent(new Event("edumind:logout"));
    }
    return Promise.reject(error);
  },
);

const STATUS_EXPLANATIONS: Record<number, string> = {
  400: "Some of the information sent wasn't accepted. Check the form and try again.",
  401: "Your session has expired. Please sign in again.",
  402: "This course needs to be paid for before you can continue.",
  403: "You don't have permission to do this.",
  404: "We couldn't find what you were looking for. It may have been moved or deleted.",
  413: "That file is too large to upload.",
  429: "You're doing that too often. Please wait a minute and try again.",
  502: "A service we depend on (such as the payment provider) didn't respond properly. Please try again in a moment.",
  503: "This feature is temporarily unavailable. Please try again later.",
};

/** Explain any API error in plain words. Shown beneath a "Failed" headline (see ErrorState and Toast). */
export function errorMessage(err: unknown, fallback = "Something unexpected went wrong. Please try again."): string {
  if (axios.isAxiosError(err)) {
    if (!err.response) {
      if (err.code === "ECONNABORTED") return "The server took too long to respond. Check your connection and try again.";
      return import.meta.env.DEV
        ? `We couldn't connect to the EduMind server at ${API_URL}. Start the backend (python manage.py runserver in the backend folder), then retry.`
        : "We couldn't connect to the EduMind server. Check your internet connection; if it's working, the server may be restarting, so try again in a minute.";
    }
    const { status } = err.response;
    const data = err.response.data as Record<string, unknown> | undefined;
    if (data && typeof data === "object" && !Array.isArray(data)) {
      if (typeof data.detail === "string") return data.detail;
      const first = Object.entries(data)[0];
      if (first) {
        const [field, val] = first;
        const msg = Array.isArray(val) ? String(val[0]) : String(val);
        return field === "non_field_errors" ? msg : `${field.replace(/_/g, " ")}: ${msg}`;
      }
    }
    if (status >= 500) return STATUS_EXPLANATIONS[status] ?? "The server ran into a problem while handling this. Please try again in a moment.";
    return STATUS_EXPLANATIONS[status] ?? fallback;
  }
  return fallback;
}
