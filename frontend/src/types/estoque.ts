export type NivelEstoque = "CRITICO" | "BAIXO" | "NORMAL";

export interface EstoqueResumo {
  total_bolsas_aptas: number;
  tipos_criticos: number;
  tipos_baixos: number;
  tipos_normais: number;
}

export interface EstoqueItem {
  tipo_sanguineo: string;
  quantidade_apta: number;
  nivel_critico: number;
  nivel_baixo: number;
  nivel: NivelEstoque;
}

export interface EstoquePainelResponse {
  hemocentro_id: number;
  hemocentro_nome: string;
  atualizado_em: string;
  resumo: EstoqueResumo;
  itens: EstoqueItem[];
}
