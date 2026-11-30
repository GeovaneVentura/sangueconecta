import { MARCADORES_INFO, type EventoTimeline } from "../../types/bolsas";
import { formatarDataHora, rotuloTipoEvento } from "../../utils/formatters";

const ROTULOS_MARCADORES = Object.fromEntries(
  MARCADORES_INFO.map((m) => [m.chave, m.rotulo]),
) as Record<string, string>;

function EventoTimelineItem({ evento }: { evento: EventoTimeline }) {
  const positivos = evento.detalhes.marcadores_positivos ?? [];
  const descartado = evento.tipo_evento === "DESCARTE_AUTOMATICO";

  return (
    <li className={`timeline-item${descartado ? " timeline-item--alert" : ""}`}>
      <div className="timeline-item__header">
        <strong className="timeline-item__title">{rotuloTipoEvento(evento.tipo_evento)}</strong>
        <time className="timeline-item__time" dateTime={evento.ocorrido_em}>
          {formatarDataHora(evento.ocorrido_em)}
        </time>
      </div>
      <p className="timeline-item__desc">{evento.descricao}</p>
      {positivos.length > 0 && (
        <p className="timeline-item__reagentes">
          Marcadores reagentes:{" "}
          {positivos.map((chave) => ROTULOS_MARCADORES[chave] ?? chave).join(", ")}
        </p>
      )}
      <p className="timeline-item__actor">Responsável pelo registro: {evento.ator_nome}</p>
    </li>
  );
}

export function BolsaTimeline({ eventos }: { eventos: EventoTimeline[] }) {
  return (
    <section className="detail-section" aria-labelledby="timeline-heading">
      <h3 id="timeline-heading" className="section-subtitle">
        Linha do tempo (log imutável)
      </h3>
      {eventos.length === 0 ? (
        <p className="empty-state">Nenhum evento registrado para esta bolsa.</p>
      ) : (
        <ol className="timeline-list">
          {eventos.map((evento) => (
            <EventoTimelineItem key={evento.id} evento={evento} />
          ))}
        </ol>
      )}
    </section>
  );
}
