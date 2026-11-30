import type { EstoqueResumo } from "../../types/estoque";

interface KpiDescritor {
  chave: keyof EstoqueResumo;
  rotulo: string;
  variante: string;
}

const DESCRITORES_KPI: KpiDescritor[] = [
  { chave: "total_bolsas_aptas", rotulo: "Total de bolsas aptas", variante: "total" },
  { chave: "tipos_criticos", rotulo: "Tipos críticos", variante: "critico" },
  { chave: "tipos_baixos", rotulo: "Tipos baixos", variante: "baixo" },
  { chave: "tipos_normais", rotulo: "Tipos normais", variante: "normal" },
];

export function EstoqueResumoCards({ resumo }: { resumo: EstoqueResumo }) {
  return (
    <section aria-label="Resumo do estoque" className="stock-summary-grid">
      {DESCRITORES_KPI.map((kpi) => (
        <article key={kpi.chave} className={`kpi-card kpi-card--${kpi.variante}`}>
          <span className="kpi-card__label">{kpi.rotulo}</span>
          <strong className="kpi-card__value">{resumo[kpi.chave]}</strong>
        </article>
      ))}
    </section>
  );
}
