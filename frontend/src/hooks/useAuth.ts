import { useCallback, useEffect, useState } from "react";
import { ApiError } from "../services/apiClient";
import { encerrarSessao, obterUsuarioSessao, realizarLogin } from "../services/authService";
import { obterTokenArmazenado } from "../services/tokenStorage";
import type { LoginPayload, UsuarioAutenticado } from "../types/auth";

export function useAuth() {
  const [usuario, setUsuario] = useState<UsuarioAutenticado | null>(null);
  const [carregandoSessao, setCarregandoSessao] = useState<boolean>(() =>
    Boolean(obterTokenArmazenado()),
  );

  useEffect(() => {
    if (!obterTokenArmazenado()) {
      return;
    }
    let ativo = true;
    obterUsuarioSessao()
      .then((dados) => {
        if (ativo) setUsuario(dados);
      })
      .catch((erro: unknown) => {
        if (erro instanceof ApiError && erro.status === 401) encerrarSessao();
      })
      .finally(() => {
        if (ativo) setCarregandoSessao(false);
      });
    return () => {
      ativo = false;
    };
  }, []);

  const entrar = useCallback(async (payload: LoginPayload): Promise<UsuarioAutenticado> => {
    const resposta = await realizarLogin(payload);
    setUsuario(resposta.usuario);
    return resposta.usuario;
  }, []);

  const sair = useCallback(() => {
    encerrarSessao();
    setUsuario(null);
  }, []);

  return { usuario, carregandoSessao, entrar, sair };
}
