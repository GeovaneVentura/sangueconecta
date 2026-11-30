import type { LoginPayload, LoginResponse, UsuarioAutenticado } from "../types/auth";
import { apiGet, apiPost } from "./apiClient";
import { removerToken, salvarToken } from "./tokenStorage";

export async function realizarLogin(payload: LoginPayload): Promise<LoginResponse> {
  const resposta = await apiPost<LoginResponse, LoginPayload>("/api/v1/auth/login", payload, false);
  salvarToken(resposta.access_token);
  return resposta;
}

export function obterUsuarioSessao(): Promise<UsuarioAutenticado> {
  return apiGet<UsuarioAutenticado>("/api/v1/auth/me", true);
}

export function encerrarSessao(): void {
  removerToken();
}
