import type { EstoqueItem } from "../../types/estoque";
import { rotuloNivelEstoque } from "../../utils/formatters";

function calcularReferenciaBarra(item: EstoqueItem): number {
  return Math.max(item.nivel_baixo + 2, item.quantidade_apta, 1);
}

function calcularPercentualBarra(item: EstoqueItem, referencia: number): number {
  return Math.min(100, Math.round((item.quantidade_apta / referencia) * 100));
}

export function EstoqueTipoCard({ item }: { item: EstoqueItem }) {
  const nivelSlug = item.nivel.toLowerCase();
  const referencia = calcularReferenciaBarra(item);
  const percentual = calcularPercentualBarra(item, referencia);
  const unidade = item.quantidade_apta === 1 ? "bolsa apta" : "bolsas aptas";
  const rotuloNivel = rotuloNivelEstoque(item.nivel);

  return (
    <article className={`stock-card stock-card--${nivelSlug}`}>
      <div className="stock-card__header">
        <h2 className="stock-card__type">{item.tipo_sanguineo}</h2>
        <span className={`badge badge--nivel-${nivelSlug}`}>{rotuloNivel}</span>
      </div>
      <div className="stock-card__qty-row">
        <strong className="stock-card__qty">{item.quantidade_apta}</strong>
        <span className="stock-card__unit">{unidade}</span>
      </div>
      <div
        className="stock-meter"
        role="progressbar"
        aria-valuenow={item.quantidade_apta}
        aria-valuemin={0}
        aria-valuemax={referencia}
        aria-label={`Estoque de ${item.tipo_sanguineo}: ${item.quantidade_apta} ${unidade}, nível ${rotuloNivel}`}
      >
        <div
          className={`stock-meter__fill stock-meter__fill--${nivelSlug}`}
          style={{ width: `${percentual}%` }}
        />
      </div>
      <p className="stock-card__thresholds">
        Crítico ≤ {item.nivel_critico} · Baixo ≤ {item.nivel_baixo}
      </p>
    </article>
  );
}
