import { MARCADORES_INFO, type TriagemDetalhe } from "../../types/bolsas";
import { formatarDataHora } from "../../utils/formatters";

export function TriagemResultadoCard({ triagem }: { triagem: TriagemDetalhe }) {
  const descartada = triagem.resultado_final === "DESCARTADA";

  return (
    <section className="detail-section" aria-labelledby="triagem-resultado-titulo">
      <h3 id="triagem-resultado-titulo" className="section-subtitle">
        Resultado da triagem sorológica
      </h3>
      {descartada && (
        <div className="feedback feedback--error" role="status">
          <p className="feedback__detail">
            Bolsa descartada e bloqueada automaticamente para qualquer operação de estoque.
          </p>
        </div>
      )}
      <dl className="markers-result-grid">
        {MARCADORES_INFO.map((m) => {
          const valor = triagem[m.chave];
          return (
            <div key={m.chave} className="marker-box">
              <dt>{m.rotulo}</dt>
              <dd className={valor === "POSITIVO" ? "text-danger" : "text-ok"}>{valor}</dd>
            </div>
          );
        })}
      </dl>
      <p className="triagem-meta">
        Realizada por <strong>{triagem.operador_nome}</strong> em{" "}
        {formatarDataHora(triagem.realizada_em)}.
        {triagem.observacoes ? ` Obs.: ${triagem.observacoes}` : ""}
      </p>
    </section>
  );
}
