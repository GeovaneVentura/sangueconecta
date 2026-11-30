export type PerfilUsuario = "OPERADOR" | "GESTOR";

export type AbaNavegacao = "bolsas" | "estoque" | "status";

export interface UsuarioAutenticado {
  id: number;
  nome: string;
  email: string;
  perfil: PerfilUsuario;
  hemocentro_id: number;
  hemocentro_nome: string;
}

export interface LoginPayload {
  email: string;
  senha: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  usuario: UsuarioAutenticado;
}
