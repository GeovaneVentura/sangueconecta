export type TipoSanguineo = "A+" | "A-" | "B+" | "B-" | "AB+" | "AB-" | "O+" | "O-";

export type StatusBolsa = "COLETADA" | "APTA" | "DESCARTADA";

export type ResultadoMarcador = "NEGATIVO" | "POSITIVO";

export type ChaveMarcador = "hiv" | "hepatite_b" | "hepatite_c" | "sifilis" | "chagas";

export const TIPOS_SANGUINEOS: readonly TipoSanguineo[] = [
  "A+",
  "A-",
  "B+",
  "B-",
  "AB+",
  "AB-",
  "O+",
  "O-",
];

export const MARCADORES_INFO: readonly { chave: ChaveMarcador; rotulo: string }[] = [
  { chave: "hiv", rotulo: "HIV" },
  { chave: "hepatite_b", rotulo: "Hepatite B" },
  { chave: "hepatite_c", rotulo: "Hepatite C" },
  { chave: "sifilis", rotulo: "Sífilis" },
  { chave: "chagas", rotulo: "Chagas" },
];

export interface DoadorItem {
  id: number;
  codigo_doador: string;
  nome: string;
  tipo_sanguineo: TipoSanguineo;
}

export interface DoadorListResponse {
  items: DoadorItem[];
  total: number;
}

export interface FiltrosBolsa {
  status: StatusBolsa | "";
  tipo_sanguineo: TipoSanguineo | "";
  codigo: string;
}

export interface BolsaCreatePayload {
  doador_id: number;
  data_coleta: string;
  volume_ml: number;
  responsavel_coleta: string;
}

export interface BolsaCreateResponse {
  id: number;
  codigo_unico: string;
  doador_id: number;
  doador_nome: string;
  hemocentro_id: number;
  tipo_sanguineo: TipoSanguineo;
  volume_ml: number;
  data_coleta: string;
  responsavel_coleta: string;
  status: StatusBolsa;
  bloqueada: boolean;
  criado_em: string;
}

export interface BolsaResumo {
  id: number;
  codigo_unico: string;
  doador_id: number;
  doador_nome: string;
  tipo_sanguineo: TipoSanguineo;
  volume_ml: number;
  data_coleta: string;
  status: StatusBolsa;
  bloqueada: boolean;
}

export interface BolsaListResponse {
  items: BolsaResumo[];
  total: number;
}

export interface TriagemCreatePayload {
  hiv: ResultadoMarcador;
  hepatite_b: ResultadoMarcador;
  hepatite_c: ResultadoMarcador;
  sifilis: ResultadoMarcador;
  chagas: ResultadoMarcador;
  observacoes?: string;
}

export interface TriagemResumo {
  id: number;
  hiv: ResultadoMarcador;
  hepatite_b: ResultadoMarcador;
  hepatite_c: ResultadoMarcador;
  sifilis: ResultadoMarcador;
  chagas: ResultadoMarcador;
  resultado_final: "APTA" | "DESCARTADA";
  observacoes: string | null;
  realizada_em: string;
}

export interface TriagemDetalhe extends TriagemResumo {
  operador_nome: string;
}

export interface TriagemRegistroResponse {
  bolsa_id: number;
  codigo_unico: string;
  status_bolsa: StatusBolsa;
  bloqueada: boolean;
  triagem: TriagemResumo;
}

export interface BolsaDetalhe extends BolsaCreateResponse {
  triagem: TriagemDetalhe | null;
}

export interface EventoTimeline {
  id: number;
  tipo_evento: string;
  descricao: string;
  detalhes: {
    volume_ml?: number;
    tipo_sanguineo?: string;
    marcadores_positivos?: string[];
  };
  ator_nome: string;
  ocorrido_em: string;
}

export interface TimelineBolsaResponse {
  bolsa_id: number;
  codigo_unico: string;
  status_atual: StatusBolsa;
  bloqueada: boolean;
  eventos: EventoTimeline[];
}
