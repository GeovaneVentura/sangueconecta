import { type FormEvent, useState } from "react";
import { registrarTriagem } from "../../services/bolsasService";
import {
  MARCADORES_INFO,
  type ChaveMarcador,
  type ResultadoMarcador,
  type TriagemCreatePayload,
} from "../../types/bolsas";

const ESTADO_INICIAL: Record<ChaveMarcador, ResultadoMarcador> = {
  hiv: "NEGATIVO",
  hepatite_b: "NEGATIVO",
  hepatite_c: "NEGATIVO",
  sifilis: "NEGATIVO",
  chagas: "NEGATIVO",
};

function SelectMarcador({
  chave,
  rotulo,
  valor,
  onAlterar,
}: {
  chave: ChaveMarcador;
  rotulo: string;
  valor: ResultadoMarcador;
  onAlterar: (chave: ChaveMarcador, valor: ResultadoMarcador) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor={`triagem-${chave}`} className="field-label">
        {rotulo}
      </label>
      <select
        id={`triagem-${chave}`}
        className={`field-input${valor === "POSITIVO" ? " field-input--danger" : ""}`}
        value={valor}
        onChange={(e) => onAlterar(chave, e.target.value as ResultadoMarcador)}
      >
        <option value="NEGATIVO">Negativo (Não reagente)</option>
        <option value="POSITIVO">Positivo (Reagente)</option>
      </select>
    </div>
  );
}

function CampoObservacoesTriagem({
  observacoes,
  onChange,
}: {
  observacoes: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor="triagem-obs" className="field-label">
        Observações (opcional)
      </label>
      <textarea
        id="triagem-obs"
        className="field-input"
        rows={2}
        maxLength={500}
        value={observacoes}
        onChange={(e) => onChange(e.target.value)}
      />
    </div>
  );
}

function RodapeTriagem({
  temReagente,
  erro,
  enviando,
}: {
  temReagente: boolean;
  erro: string | null;
  enviando: boolean;
}) {
  return (
    <>
      {temReagente && (
        <div className="feedback feedback--error" role="status">
          <p className="feedback__detail">
            Atenção: há marcador reagente (POSITIVO). Ao salvar, a bolsa será{" "}
            <strong>descartada e bloqueada automaticamente</strong>.
          </p>
        </div>
      )}
      {erro && (
        <div className="feedback feedback--error" role="alert">
          <p className="feedback__detail">{erro}</p>
        </div>
      )}
      <div>
        <button type="submit" className="primary-button" disabled={enviando}>
          {enviando ? "Salvando triagem..." : "Confirmar resultado da triagem"}
        </button>
      </div>
    </>
  );
}

function useTriagemSubmit(bolsaId: number, onTriagemSalva: () => void) {
  const [marcadores, setMarcadores] = useState(ESTADO_INICIAL);
  const [observacoes, setObservacoes] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  function atualizarMarcador(chave: ChaveMarcador, valor: ResultadoMarcador) {
    setMarcadores((atual) => ({ ...atual, [chave]: valor }));
  }

  async function handleSubmit(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    setErro(null);
    setEnviando(true);
    const payload: TriagemCreatePayload = {
      ...marcadores,
      observacoes: observacoes.trim() || undefined,
    };
    try {
      await registrarTriagem(bolsaId, payload);
      onTriagemSalva();
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Erro ao registrar triagem.");
    } finally {
      setEnviando(false);
    }
  }

  return {
    marcadores,
    observacoes,
    setObservacoes,
    enviando,
    erro,
    atualizarMarcador,
    handleSubmit,
  };
}

export function TriagemForm({
  bolsaId,
  onTriagemSalva,
}: {
  bolsaId: number;
  onTriagemSalva: () => void;
}) {
  const form = useTriagemSubmit(bolsaId, onTriagemSalva);
  const temReagente = Object.values(form.marcadores).some((v) => v === "POSITIVO");

  return (
    <section className="detail-section" aria-labelledby="triagem-form-titulo">
      <h3 id="triagem-form-titulo" className="section-subtitle">
        Registrar triagem sorológica (US11 / US13)
      </h3>
      <form className="form-stack" onSubmit={(e) => void form.handleSubmit(e)}>
        <div className="markers-grid">
          {MARCADORES_INFO.map((m) => (
            <SelectMarcador
              key={m.chave}
              chave={m.chave}
              rotulo={m.rotulo}
              valor={form.marcadores[m.chave]}
              onAlterar={form.atualizarMarcador}
            />
          ))}
        </div>
        <CampoObservacoesTriagem observacoes={form.observacoes} onChange={form.setObservacoes} />
        <RodapeTriagem temReagente={temReagente} erro={form.erro} enviando={form.enviando} />
      </form>
    </section>
  );
}
