import { apiGet } from "./apiClient";

export interface HealthResponse {
  status: string;
  api: string;
  database: string;
}

export interface HealthCheckResult {
  data: HealthResponse;
  elapsedMs: number;
}

/**
 * Consulta a rota /health da API e mede o tempo de resposta (útil para observar cold start).
 */
export async function checkHealth(): Promise<HealthCheckResult> {
  const startedAt = performance.now();
  const data = await apiGet<HealthResponse>("/health");
  const elapsedMs = Math.round(performance.now() - startedAt);
  return { data, elapsedMs };
}
