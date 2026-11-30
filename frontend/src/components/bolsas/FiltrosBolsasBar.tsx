import {
  TIPOS_SANGUINEOS,
  type FiltrosBolsa,
  type StatusBolsa,
  type TipoSanguineo,
} from "../../types/bolsas";

interface FiltrosBolsasBarProps {
  filtros: FiltrosBolsa;
  onChange: (novos: FiltrosBolsa) => void;
  onAtualizar: () => void;
}

const OPCOES_STATUS = [
  { valor: "COLETADA", rotulo: "Coletada" },
  { valor: "APTA", rotulo: "Apta" },
  { valor: "DESCARTADA", rotulo: "Descartada" },
];

function SelectFiltro({
  id,
  rotulo,
  valor,
  opcoes,
  onAlterar,
}: {
  id: string;
  rotulo: string;
  valor: string;
  opcoes: readonly { valor: string; rotulo: string }[];
  onAlterar: (valor: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor={id} className="field-label">
        {rotulo}
      </label>
      <select
        id={id}
        className="field-input"
        value={valor}
        onChange={(e) => onAlterar(e.target.value)}
      >
        <option value="">Todos</option>
        {opcoes.map((op) => (
          <option key={op.valor} value={op.valor}>
            {op.rotulo}
          </option>
        ))}
      </select>
    </div>
  );
}

export function FiltrosBolsasBar({ filtros, onChange, onAtualizar }: FiltrosBolsasBarProps) {
  const opcoesTipos = TIPOS_SANGUINEOS.map((t) => ({ valor: t, rotulo: t }));

  return (
    <div className="filters-bar" role="search" aria-label="Filtros de bolsas">
      <div className="field-group">
        <label htmlFor="filtro-codigo" className="field-label">
          Código da bolsa
        </label>
        <input
          id="filtro-codigo"
          type="search"
          className="field-input"
          placeholder="Ex.: SC-2026 ou SEED08"
          value={filtros.codigo}
          onChange={(e) => onChange({ ...filtros, codigo: e.target.value })}
        />
      </div>
      <SelectFiltro
        id="filtro-status"
        rotulo="Status"
        valor={filtros.status}
        opcoes={OPCOES_STATUS}
        onAlterar={(v) => onChange({ ...filtros, status: v as StatusBolsa | "" })}
      />
      <SelectFiltro
        id="filtro-tipo"
        rotulo="Tipo sanguíneo"
        valor={filtros.tipo_sanguineo}
        opcoes={opcoesTipos}
        onAlterar={(v) => onChange({ ...filtros, tipo_sanguineo: v as TipoSanguineo | "" })}
      />
      <button type="button" className="secondary-button" onClick={onAtualizar}>
        Atualizar
      </button>
    </div>
  );
}
