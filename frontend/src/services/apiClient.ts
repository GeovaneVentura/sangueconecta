/**
 * Cliente HTTP centralizado do frontend.
 * Lê exclusivamente VITE_API_URL (sem endereços fixos no código).
 */

import { obterTokenArmazenado } from "./tokenStorage";

export interface ApiErrorDetail {
  field?: string;
  reason?: string;
}

interface ApiErrorEnvelope {
  error?: {
    code?: string;
    message?: string;
    details?: ApiErrorDetail[];
  };
}

interface ApiRequestOptions {
  method?: "GET" | "POST";
  body?: unknown;
  autenticado?: boolean;
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: ApiErrorDetail[];

  constructor(status: number, code: string, message: string, details: ApiErrorDetail[] = []) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

function getApiBaseUrl(): string {
  const rawUrl = import.meta.env.VITE_API_URL?.trim();
  if (!rawUrl) {
    throw new Error("Variável VITE_API_URL não configurada.");
  }
  return rawUrl.replace(/\/+$/, "");
}

function construirHeaders(autenticado: boolean, temCorpo: boolean): Record<string, string> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (temCorpo) {
    headers["Content-Type"] = "application/json";
  }
  if (autenticado) {
    const token = obterTokenArmazenado();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }
  return headers;
}

async function extrairErroApi(response: Response): Promise<ApiError> {
  const mensagemPadrao = `Falha na requisição (HTTP ${response.status}).`;
  try {
    const payload = (await response.json()) as ApiErrorEnvelope;
    const erro = payload.error;
    if (erro?.message) {
      return new ApiError(
        response.status,
        erro.code ?? "API_ERROR",
        erro.message,
        erro.details ?? [],
      );
    }
  } catch {
    // Mantém erro padrão se o corpo não for JSON válido.
  }
  return new ApiError(response.status, "API_ERROR", mensagemPadrao);
}

export async function apiRequest<T>(path: string, options: ApiRequestOptions = {}): Promise<T> {
  const baseUrl = getApiBaseUrl();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const method = options.method ?? "GET";
  const temCorpo = options.body !== undefined;

  const response = await fetch(`${baseUrl}${normalizedPath}`, {
    method,
    headers: construirHeaders(options.autenticado ?? false, temCorpo),
    body: temCorpo ? JSON.stringify(options.body) : undefined,
  });

  if (!response.ok) {
    throw await extrairErroApi(response);
  }
  return (await response.json()) as T;
}

export function apiGet<T>(path: string, autenticado = false): Promise<T> {
  return apiRequest<T>(path, { method: "GET", autenticado });
}

export function apiPost<TResponse, TBody>(
  path: string,
  body: TBody,
  autenticado = true,
): Promise<TResponse> {
  return apiRequest<TResponse>(path, { method: "POST", body, autenticado });
}
