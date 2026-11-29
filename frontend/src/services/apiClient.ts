/**
 * Cliente HTTP centralizado do frontend.
 * Lê exclusivamente VITE_API_URL (sem endereços fixos no código).
 */

interface ApiErrorEnvelope {
  error?: {
    code?: string;
    message?: string;
  };
}

function getApiBaseUrl(): string {
  const rawUrl = import.meta.env.VITE_API_URL?.trim();
  if (!rawUrl) {
    throw new Error("Variável VITE_API_URL não configurada.");
  }
  return rawUrl.replace(/\/+$/, "");
}

export async function apiGet<T>(path: string): Promise<T> {
  const baseUrl = getApiBaseUrl();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;

  const response = await fetch(`${baseUrl}${normalizedPath}`, {
    method: "GET",
    headers: {
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    let errorMessage = `Falha na requisição (HTTP ${response.status}).`;
    try {
      const payload = (await response.json()) as ApiErrorEnvelope;
      if (payload.error?.message) {
        errorMessage = payload.error.message;
      }
    } catch {
      // Mantém mensagem padrão se o corpo não for JSON válido.
    }
    throw new Error(errorMessage);
  }

  return (await response.json()) as T;
}
