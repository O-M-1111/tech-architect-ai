import axios, { AxiosError, AxiosInstance, AxiosRequestConfig } from 'axios';
import { clearToken, getToken } from '@/lib/authToken';

export interface ApiEnvelope<T> {
  data: T;
  meta: Record<string, unknown>;
}

export interface ApiErrorBody {
  error: { code: string; message: string; details?: unknown[] };
  meta?: Record<string, unknown>;
}

export class ApiError extends Error {
  code: string;
  status: number;
  details: unknown[];
  constructor(status: number, code: string, message: string, details: unknown[] = []) {
    super(message);
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

const client: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api',
  timeout: 30_000,
  headers: { 'Content-Type': 'application/json' },
});

client.interceptors.request.use((config) => {
  const token = getToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

client.interceptors.response.use(
  (r) => r,
  (error: AxiosError<ApiErrorBody>) => {
    const status = error.response?.status ?? 0;
    if (status === 401) clearToken();
    const body = error.response?.data;
    const code = body?.error?.code ?? 'NETWORK_ERROR';
    const message = body?.error?.message ?? error.message ?? 'Request failed';
    const details = body?.error?.details ?? [];
    return Promise.reject(new ApiError(status, code, message, details));
  },
);

export async function apiGet<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
  const r = await client.get<ApiEnvelope<T>>(url, config);
  return r.data.data;
}

export async function apiPost<T>(url: string, body?: unknown, config?: AxiosRequestConfig): Promise<T> {
  const r = await client.post<ApiEnvelope<T>>(url, body, config);
  return r.data.data;
}

export async function apiPut<T>(url: string, body?: unknown): Promise<T> {
  const r = await client.put<ApiEnvelope<T>>(url, body);
  return r.data.data;
}

export async function apiDelete(url: string): Promise<void> {
  await client.delete(url);
}

export default client;
