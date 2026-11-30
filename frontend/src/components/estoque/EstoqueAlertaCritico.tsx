import type { EstoqueItem } from "../../types/estoque";

export function EstoqueAlertaCritico({ itens }: { itens: EstoqueItem[] }) {
  const criticos = itens.filter((item) => item.nivel === "CRITICO");

  if (criticos.length === 0) {
    return (
      <section className="feedback feedback--ok" role="status" aria-live="polite">
        <p className="feedback__headline">Nenhum tipo sanguíneo em nível crítico</p>
        <p className="feedback__detail">
          Todos os tipos monitorados estão acima do limiar crítico para bolsas aptas.
        </p>
      </section>
    );
  }

  return (
    <section className="feedback feedback--error stock-alert" role="status" aria-live="polite">
      <p className="feedback__headline">
        Alerta de nível crítico ({criticos.length}{" "}
        {criticos.length === 1 ? "tipo sanguíneo" : "tipos sanguíneos"})
      </p>
      <p className="feedback__detail">
        Somente bolsas com status <strong>Apta</strong> e não bloqueadas entram na contagem
        disponível. Priorize reposição ou triagem dos tipos abaixo:
      </p>
      <ul className="stock-alert__chips" aria-label="Tipos sanguíneos em nível crítico">
        {criticos.map((item) => (
          <li key={item.tipo_sanguineo} className="stock-alert__chip">
            {item.tipo_sanguineo} ({item.quantidade_apta} aptas)
          </li>
        ))}
      </ul>
    </section>
  );
}
