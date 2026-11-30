import { useCallback, useEffect, useState } from "react";
import { listarBolsas } from "../services/bolsasService";
import type { BolsaResumo, FiltrosBolsa } from "../types/bolsas";

const FILTROS_INICIAIS: FiltrosBolsa = { status: "", tipo_sanguineo: "", codigo: "" };

export function useBolsas() {
  const [filtros, setFiltros] = useState<FiltrosBolsa>(FILTROS_INICIAIS);
  const [bolsas, setBolsas] = useState<BolsaResumo[]>([]);
  const [carregando, setCarregando] = useState(true);
  const [erro, setErro] = useState<string | null>(null);
  const [selecionadaId, setSelecionadaId] = useState<number | null>(null);

  const recarregar = useCallback(async () => {
    setCarregando(true);
    setErro(null);
    try {
      const resposta = await listarBolsas(filtros);
      setBolsas(resposta.items);
      setSelecionadaId((atual) =>
        atual && resposta.items.some((b) => b.id === atual)
          ? atual
          : (resposta.items[0]?.id ?? null),
      );
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Erro ao carregar bolsas.");
    } finally {
      setCarregando(false);
    }
  }, [filtros]);

  useEffect(() => {
    void recarregar();
  }, [recarregar]);

  return {
    filtros,
    setFiltros,
    bolsas,
    carregando,
    erro,
    selecionadaId,
    setSelecionadaId,
    recarregar,
  };
}
