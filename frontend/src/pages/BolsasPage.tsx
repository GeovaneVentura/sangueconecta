import { useState } from "react";
import { BolsaDetalhePanel } from "../components/bolsas/BolsaDetalhePanel";
import { BolsasList } from "../components/bolsas/BolsasList";
import { FiltrosBolsasBar } from "../components/bolsas/FiltrosBolsasBar";
import { NovaBolsaForm } from "../components/bolsas/NovaBolsaForm";
import { useBolsaDetalhe } from "../hooks/useBolsaDetalhe";
import { useBolsas } from "../hooks/useBolsas";
import type { BolsaCreateResponse } from "../types/bolsas";
import type { PerfilUsuario, UsuarioAutenticado } from "../types/auth";

function CabecalhoBolsas({
  perfil,
  exibindoNovaColeta,
  onAbrirNovaColeta,
}: {
  perfil: PerfilUsuario;
  exibindoNovaColeta: boolean;
  onAbrirNovaColeta: () => void;
}) {
  return (
    <div className="page-header no-print">
      <div>
        <h1 className="page-title">Registro e Rastreabilidade de Bolsas</h1>
        <p className="page-subtitle">
          Coleta, código QR, triagem sorológica e linha do tempo auditável (US09–US13)
        </p>
      </div>
      {perfil === "OPERADOR" && !exibindoNovaColeta && (
        <button type="button" className="primary-button" onClick={onAbrirNovaColeta}>
          + Registrar Coleta
        </button>
      )}
    </div>
  );
}

function LayoutMestreDetalheBolsas({
  perfil,
  bolsasHook,
  detalheHook,
  onTriagemSalva,
}: {
  perfil: PerfilUsuario;
  bolsasHook: ReturnType<typeof useBolsas>;
  detalheHook: ReturnType<typeof useBolsaDetalhe>;
  onTriagemSalva: () => void;
}) {
  return (
    <div className="bags-layout">
      <div className="bags-list-col no-print">
        <BolsasList
          bolsas={bolsasHook.bolsas}
          carregando={bolsasHook.carregando}
          erro={bolsasHook.erro}
          selecionadaId={bolsasHook.selecionadaId}
          onSelecionar={bolsasHook.setSelecionadaId}
          onTentarNovamente={() => void bolsasHook.recarregar()}
        />
      </div>
      <div className="bags-detail-col">
        <BolsaDetalhePanel
          perfil={perfil}
          detalhe={detalheHook.detalhe}
          timeline={detalheHook.timeline}
          carregando={detalheHook.carregando}
          erro={detalheHook.erro}
          onTriagemSalva={onTriagemSalva}
          onTentarNovamente={() => void detalheHook.recarregar()}
        />
      </div>
    </div>
  );
}

export function BolsasPage({ usuario }: { usuario: UsuarioAutenticado }) {
  const bolsasHook = useBolsas();
  const detalheHook = useBolsaDetalhe(bolsasHook.selecionadaId);
  const [exibindoNovaColeta, setExibindoNovaColeta] = useState(false);

  function handleBolsaCriada(bolsa: BolsaCreateResponse) {
    setExibindoNovaColeta(false);
    bolsasHook.setSelecionadaId(bolsa.id);
    void bolsasHook.recarregar();
  }

  function handleTriagemSalva() {
    void bolsasHook.recarregar();
    void detalheHook.recarregar();
  }

  return (
    <div className="page-container">
      <CabecalhoBolsas
        perfil={usuario.perfil}
        exibindoNovaColeta={exibindoNovaColeta}
        onAbrirNovaColeta={() => setExibindoNovaColeta(true)}
      />
      {exibindoNovaColeta && (
        <NovaBolsaForm
          onBolsaCriada={handleBolsaCriada}
          onCancelar={() => setExibindoNovaColeta(false)}
        />
      )}
      <FiltrosBolsasBar
        filtros={bolsasHook.filtros}
        onChange={bolsasHook.setFiltros}
        onAtualizar={() => void bolsasHook.recarregar()}
      />
      <LayoutMestreDetalheBolsas
        perfil={usuario.perfil}
        bolsasHook={bolsasHook}
        detalheHook={detalheHook}
        onTriagemSalva={handleTriagemSalva}
      />
    </div>
  );
}
