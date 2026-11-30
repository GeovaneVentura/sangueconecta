import type { BolsaDetalhe, TimelineBolsaResponse } from "../../types/bolsas";
import type { PerfilUsuario } from "../../types/auth";
import { BolsaQrCard } from "./BolsaQrCard";
import { BolsaTimeline } from "./BolsaTimeline";
import { TriagemForm } from "./TriagemForm";
import { TriagemResultadoCard } from "./TriagemResultadoCard";

interface BolsaDetalhePanelProps {
  perfil: PerfilUsuario;
  detalhe: BolsaDetalhe | null;
  timeline: TimelineBolsaResponse | null;
  carregando: boolean;
  erro: string | null;
  onTriagemSalva: () => void;
  onTentarNovamente: () => void;
}

function SecaoTriagemPanel({
  perfil,
  detalhe,
  onTriagemSalva,
}: {
  perfil: PerfilUsuario;
  detalhe: BolsaDetalhe;
  onTriagemSalva: () => void;
}) {
  if (detalhe.triagem) {
    return <TriagemResultadoCard triagem={detalhe.triagem} />;
  }
  if (perfil === "OPERADOR" && detalhe.status === "COLETADA" && !detalhe.bloqueada) {
    return <TriagemForm bolsaId={detalhe.id} onTriagemSalva={onTriagemSalva} />;
  }
  return (
    <section className="detail-section">
      <h3 className="section-subtitle">Triagem sorológica</h3>
      <p className="empty-state">Aguardando registro da triagem por um Operador do Hemocentro.</p>
    </section>
  );
}

function PainelErroBolsa({
  erro,
  onTentarNovamente,
}: {
  erro: string;
  onTentarNovamente: () => void;
}) {
  return (
    <div className="panel-card feedback feedback--error" role="alert">
      <p className="feedback__detail">{erro}</p>
      <button type="button" className="secondary-button" onClick={onTentarNovamente}>
        Tentar novamente
      </button>
    </div>
  );
}

export function BolsaDetalhePanel({
  perfil,
  detalhe,
  timeline,
  carregando,
  erro,
  onTriagemSalva,
  onTentarNovamente,
}: BolsaDetalhePanelProps) {
  if (carregando) {
    return (
      <div className="panel-card feedback feedback--loading" role="status" aria-live="polite">
        <p className="feedback__detail">Carregando detalhes e linha do tempo da bolsa...</p>
      </div>
    );
  }
  if (erro) {
    return <PainelErroBolsa erro={erro} onTentarNovamente={onTentarNovamente} />;
  }
  if (!detalhe) {
    return (
      <div className="panel-card empty-state" role="status">
        <p>
          Selecione uma bolsa na lista ao lado para visualizar QR Code, triagem e linha do tempo.
        </p>
      </div>
    );
  }
  return (
    <div className="panel-card detail-stack">
      <BolsaQrCard detalhe={detalhe} />
      <SecaoTriagemPanel perfil={perfil} detalhe={detalhe} onTriagemSalva={onTriagemSalva} />
      <BolsaTimeline eventos={timeline?.eventos ?? []} />
    </div>
  );
}
