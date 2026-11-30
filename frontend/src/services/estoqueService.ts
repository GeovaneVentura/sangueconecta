import { apiGet } from "./apiClient";
import type { EstoquePainelResponse } from "../types/estoque";

export function obterPainelEstoque(): Promise<EstoquePainelResponse> {
  return apiGet<EstoquePainelResponse>("/api/v1/estoque", true);
}
