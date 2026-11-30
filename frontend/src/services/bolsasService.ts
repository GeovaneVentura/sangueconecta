import type {
  BolsaCreatePayload,
  BolsaCreateResponse,
  BolsaDetalhe,
  BolsaListResponse,
  FiltrosBolsa,
  TimelineBolsaResponse,
  TriagemCreatePayload,
  TriagemRegistroResponse,
} from "../types/bolsas";
import { apiGet, apiPost } from "./apiClient";

export function listarBolsas(filtros: FiltrosBolsa): Promise<BolsaListResponse> {
  const params = new URLSearchParams();
  if (filtros.status) params.set("status", filtros.status);
  if (filtros.tipo_sanguineo) params.set("tipo_sanguineo", filtros.tipo_sanguineo);
  if (filtros.codigo.trim()) params.set("codigo", filtros.codigo.trim());

  const query = params.toString();
  const sufixo = query ? `?${query}` : "";
  return apiGet<BolsaListResponse>(`/api/v1/bolsas${sufixo}`, true);
}

export function criarBolsa(payload: BolsaCreatePayload): Promise<BolsaCreateResponse> {
  return apiPost<BolsaCreateResponse, BolsaCreatePayload>("/api/v1/bolsas", payload, true);
}

export function obterDetalheBolsa(bolsaId: number): Promise<BolsaDetalhe> {
  return apiGet<BolsaDetalhe>(`/api/v1/bolsas/${bolsaId}`, true);
}

export function registrarTriagem(
  bolsaId: number,
  payload: TriagemCreatePayload,
): Promise<TriagemRegistroResponse> {
  return apiPost<TriagemRegistroResponse, TriagemCreatePayload>(
    `/api/v1/bolsas/${bolsaId}/triagem`,
    payload,
    true,
  );
}

export function obterTimelineBolsa(bolsaId: number): Promise<TimelineBolsaResponse> {
  return apiGet<TimelineBolsaResponse>(`/api/v1/bolsas/${bolsaId}/timeline`, true);
}
