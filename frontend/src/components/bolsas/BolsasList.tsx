import type { BolsaResumo } from "../../types/bolsas";
import { formatarDataHora, rotuloStatusBolsa } from "../../utils/formatters";

interface BolsasListProps {
  bolsas: BolsaResumo[];
  carregando: boolean;
  erro: string | null;
  selecionadaId: number | null;
  onSelecionar: (id: number) => void;
  onTentarNovamente: () => void;
}

function BolsaListItem({
  bolsa,
  selecionada,
  onSelecionar,
}: {
  bolsa: BolsaResumo;
  selecionada: boolean;
  onSelecionar: (id: number) => void;
}) {
  return (
    <li>
      <button
        type="button"
        className={`bag-item${selecionada ? " bag-item--selected" : ""}`}
        aria-pressed={selecionada}
        onClick={() => onSelecionar(bolsa.id)}
      >
        <div className="bag-item__top">
          <span className="bag-code">{bolsa.codigo_unico}</span>
          <span className={`badge badge--${bolsa.status.toLowerCase()}`}>
            {rotuloStatusBolsa(bolsa.status)}
          </span>
        </div>
        <div className="bag-item__meta">
          <span>
            <strong>{bolsa.tipo_sanguineo}</strong> · {bolsa.volume_ml} ml
          </span>
          <span>{bolsa.doador_nome}</span>
          <span>{formatarDataHora(bolsa.data_coleta)}</span>
        </div>
      </button>
    </li>
  );
}

function ErroListaBolsas({
  erro,
  onTentarNovamente,
}: {
  erro: string;
  onTentarNovamente: () => void;
}) {
  return (
    <div className="feedback feedback--error" role="alert">
      <p className="feedback__detail">{erro}</p>
      <button type="button" className="secondary-button" onClick={onTentarNovamente}>
        Tentar novamente
      </button>
    </div>
  );
}

function CarregandoBolsas() {
  return (
    <div className="feedback feedback--loading" role="status" aria-live="polite">
      <p className="feedback__detail">
        Carregando bolsas... No plano gratuito do Render, a primeira consulta após hibernação pode
        levar até 1 minuto.
      </p>
    </div>
  );
}

export function BolsasList({
  bolsas,
  carregando,
  erro,
  selecionadaId,
  onSelecionar,
  onTentarNovamente,
}: BolsasListProps) {
  if (carregando) return <CarregandoBolsas />;
  if (erro) return <ErroListaBolsas erro={erro} onTentarNovamente={onTentarNovamente} />;
  if (bolsas.length === 0) {
    return (
      <div className="empty-state" role="status">
        <p>Nenhuma bolsa encontrada para os filtros selecionados.</p>
      </div>
    );
  }
  return (
    <ul className="bag-list" aria-label="Bolsas registradas">
      {bolsas.map((bolsa) => (
        <BolsaListItem
          key={bolsa.id}
          bolsa={bolsa}
          selecionada={bolsa.id === selecionadaId}
          onSelecionar={onSelecionar}
        />
      ))}
    </ul>
  );
}
