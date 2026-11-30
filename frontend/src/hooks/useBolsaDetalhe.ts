import { useCallback, useEffect, useState } from "react";
import { obterDetalheBolsa, obterTimelineBolsa } from "../services/bolsasService";
import type { BolsaDetalhe, TimelineBolsaResponse } from "../types/bolsas";

export function useBolsaDetalhe(bolsaId: number | null) {
  const [detalhe, setDetalhe] = useState<BolsaDetalhe | null>(null);
  const [timeline, setTimeline] = useState<TimelineBolsaResponse | null>(null);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  const recarregar = useCallback(async () => {
    if (bolsaId === null) {
      setDetalhe(null);
      setTimeline(null);
      return;
    }
    setCarregando(true);
    setErro(null);
    try {
      const [det, tl] = await Promise.all([
        obterDetalheBolsa(bolsaId),
        obterTimelineBolsa(bolsaId),
      ]);
      setDetalhe(det);
      setTimeline(tl);
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Erro ao carregar detalhes da bolsa.");
    } finally {
      setCarregando(false);
    }
  }, [bolsaId]);

  useEffect(() => {
    void recarregar();
  }, [recarregar]);

  return { detalhe, timeline, carregando, erro, recarregar };
}
