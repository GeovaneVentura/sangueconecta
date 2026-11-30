import { useCallback, useEffect, useState } from "react";
import { obterPainelEstoque } from "../services/estoqueService";
import type { EstoquePainelResponse } from "../types/estoque";

export function useEstoque() {
  const [painel, setPainel] = useState<EstoquePainelResponse | null>(null);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState<string | null>(null);

  const recarregar = useCallback(async () => {
    setCarregando(true);
    setErro(null);
    try {
      const dados = await obterPainelEstoque();
      setPainel(dados);
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Erro ao carregar painel de estoque.");
    } finally {
      setCarregando(false);
    }
  }, []);

  useEffect(() => {
    void recarregar();
  }, [recarregar]);

  return { painel, carregando, erro, recarregar };
}
