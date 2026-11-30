import type { StatusBolsa } from "../types/bolsas";
import type { NivelEstoque } from "../types/estoque";

const ROTULOS_STATUS: Record<StatusBolsa, string> = {
  COLETADA: "Coletada",
  APTA: "Apta",
  DESCARTADA: "Descartada",
};

const ROTULOS_NIVEL_ESTOQUE: Record<NivelEstoque, string> = {
  CRITICO: "Crítico",
  BAIXO: "Baixo",
  NORMAL: "Normal",
};

const ROTULOS_EVENTO: Record<string, string> = {
  COLETA_REGISTRADA: "Coleta registrada",
  TRIAGEM_APROVADA: "Triagem aprovada",
  DESCARTE_AUTOMATICO: "Descarte automático",
};

export function formatarDataHora(iso: string): string {
  const data = new Date(iso);
  if (Number.isNaN(data.getTime())) {
    return iso;
  }
  return new Intl.DateTimeFormat("pt-BR", {
    dateStyle: "short",
    timeStyle: "short",
  }).format(data);
}

export function obterDataHoraLocalInput(): string {
  const agora = new Date();
  const offsetMin = agora.getTimezoneOffset();
  const local = new Date(agora.getTime() - offsetMin * 60_000);
  return local.toISOString().slice(0, 16);
}

export function rotuloStatusBolsa(status: StatusBolsa): string {
  return ROTULOS_STATUS[status] ?? status;
}

export function rotuloTipoEvento(tipo: string): string {
  return ROTULOS_EVENTO[tipo] ?? tipo;
}

export function rotuloNivelEstoque(nivel: NivelEstoque): string {
  return ROTULOS_NIVEL_ESTOQUE[nivel] ?? nivel;
}
