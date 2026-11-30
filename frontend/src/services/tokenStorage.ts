const TOKEN_STORAGE_KEY = "sangueconecta_access_token";

export function obterTokenArmazenado(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function salvarToken(token: string): void {
  try {
    window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } catch {
    // Ignora falha caso armazenamento local esteja bloqueado no navegador.
  }
}

export function removerToken(): void {
  try {
    window.localStorage.removeItem(TOKEN_STORAGE_KEY);
  } catch {
    // Ignora falha caso armazenamento local esteja bloqueado no navegador.
  }
}
