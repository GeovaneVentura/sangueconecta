import { useState } from "react";
import { EstoqueAlertaCritico } from "../components/estoque/EstoqueAlertaCritico";
import { EstoqueResumoCards } from "../components/estoque/EstoqueResumoCards";
import { EstoqueTipoCard } from "../components/estoque/EstoqueTipoCard";
import { useEstoque } from "../hooks/useEstoque";
import type { EstoqueItem, EstoquePainelResponse, NivelEstoque } from "../types/estoque";
import { formatarDataHora } from "../utils/formatters";

type FiltroNivel = "" | NivelEstoque;

function CabecalhoEstoque({
  painel,
  carregando,
  onAtualizar,
}: {
  painel: EstoquePainelResponse | null;
  carregando: boolean;
  onAtualizar: () => void;
}) {
  const subtitulo = painel
    ? `${painel.hemocentro_nome} · Atualizado em ${formatarDataHora(painel.atualizado_em)}`
    : "Monitoramento de bolsas aptas por tipo sanguíneo (US15)";

  return (
    <div className="page-header">
      <div>
        <h1 className="page-title">Painel de Estoque por Tipo Sanguíneo</h1>
        <p className="page-subtitle">{subtitulo}</p>
      </div>
      <button
        type="button"
        className="secondary-button"
        disabled={carregando}
        onClick={onAtualizar}
      >
        {carregando ? "Atualizando..." : "Atualizar estoque"}
      </button>
    </div>
  );
}

function CarregandoEstoque() {
  return (
    <div className="feedback feedback--loading" role="status" aria-live="polite">
      <p className="feedback__headline">Consultando estoque disponível...</p>
      <p className="feedback__detail">
        No plano gratuito do Render, a primeira consulta após hibernação pode levar até 1 minuto.
      </p>
    </div>
  );
}

function ErroEstoque({ erro, onTentarNovamente }: { erro: string; onTentarNovamente: () => void }) {
  return (
    <div className="feedback feedback--error" role="alert">
      <p className="feedback__headline">Não foi possível carregar o painel de estoque</p>
      <p className="feedback__detail">{erro}</p>
      <div className="actions-row">
        <button type="button" className="secondary-button" onClick={onTentarNovamente}>
          Tentar novamente
        </button>
      </div>
    </div>
  );
}

function BarraFiltroEstoque({
  filtroNivel,
  totalExibidos,
  onChange,
}: {
  filtroNivel: FiltroNivel;
  totalExibidos: number;
  onChange: (nivel: FiltroNivel) => void;
}) {
  return (
    <div className="stock-toolbar">
      <div className="stock-toolbar__filter">
        <label className="field-label" htmlFor="filtro-nivel-estoque">
          Filtrar por nível
        </label>
        <select
          id="filtro-nivel-estoque"
          className="field-input"
          value={filtroNivel}
          onChange={(evento) => onChange(evento.target.value as FiltroNivel)}
        >
          <option value="">Todos os tipos</option>
          <option value="CRITICO">Crítico</option>
          <option value="BAIXO">Baixo</option>
          <option value="NORMAL">Normal</option>
        </select>
      </div>
      <p className="stock-legend">
        Exibindo {totalExibidos} {totalExibidos === 1 ? "tipo" : "tipos"} · Contabiliza
        exclusivamente bolsas Aptas e não bloqueadas.
      </p>
    </div>
  );
}

function GradeTiposEstoque({ itens }: { itens: EstoqueItem[] }) {
  if (itens.length === 0) {
    return (
      <div className="empty-state" role="status">
        <p>Nenhum tipo sanguíneo encontrado para o nível selecionado.</p>
      </div>
    );
  }

  return (
    <section aria-label="Estoque por tipo sanguíneo" className="stock-grid">
      {itens.map((item) => (
        <EstoqueTipoCard key={item.tipo_sanguineo} item={item} />
      ))}
    </section>
  );
}

function ConteudoEstoqueCarregado({
  painel,
  filtroNivel,
  onChangeFiltro,
}: {
  painel: EstoquePainelResponse;
  filtroNivel: FiltroNivel;
  onChangeFiltro: (nivel: FiltroNivel) => void;
}) {
  const itensFiltrados = filtroNivel
    ? painel.itens.filter((item) => item.nivel === filtroNivel)
    : painel.itens;

  return (
    <>
      <EstoqueResumoCards resumo={painel.resumo} />
      <EstoqueAlertaCritico itens={painel.itens} />
      <BarraFiltroEstoque
        filtroNivel={filtroNivel}
        totalExibidos={itensFiltrados.length}
        onChange={onChangeFiltro}
      />
      <GradeTiposEstoque itens={itensFiltrados} />
    </>
  );
}

function CorpoEstoque({
  painel,
  carregando,
  erro,
  onRecarregar,
}: {
  painel: EstoquePainelResponse | null;
  carregando: boolean;
  erro: string | null;
  onRecarregar: () => void;
}) {
  const [filtroNivel, setFiltroNivel] = useState<FiltroNivel>("");

  if (carregando) return <CarregandoEstoque />;
  if (erro) return <ErroEstoque erro={erro} onTentarNovamente={onRecarregar} />;
  if (!painel || painel.itens.length === 0) {
    return (
      <div className="empty-state" role="status">
        <p>Nenhum parâmetro de estoque cadastrado para este hemocentro.</p>
      </div>
    );
  }
  return (
    <ConteudoEstoqueCarregado
      painel={painel}
      filtroNivel={filtroNivel}
      onChangeFiltro={setFiltroNivel}
    />
  );
}

export function EstoquePage() {
  const { painel, carregando, erro, recarregar } = useEstoque();

  return (
    <div className="page-container">
      <CabecalhoEstoque
        painel={painel}
        carregando={carregando}
        onAtualizar={() => void recarregar()}
      />
      <CorpoEstoque
        painel={painel}
        carregando={carregando}
        erro={erro}
        onRecarregar={() => void recarregar()}
      />
    </div>
  );
}
