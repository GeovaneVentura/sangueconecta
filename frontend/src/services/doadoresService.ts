import type { DoadorListResponse } from "../types/bolsas";
import { apiGet } from "./apiClient";

export function listarDoadores(busca?: string): Promise<DoadorListResponse> {
  const query = busca?.trim() ? `?busca=${encodeURIComponent(busca.trim())}` : "";
  return apiGet<DoadorListResponse>(`/api/v1/doadores${query}`, true);
}
