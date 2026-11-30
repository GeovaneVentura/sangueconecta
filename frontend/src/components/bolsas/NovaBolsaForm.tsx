import { type FormEvent, useEffect, useState } from "react";
import { criarBolsa } from "../../services/bolsasService";
import { listarDoadores } from "../../services/doadoresService";
import type { BolsaCreateResponse, DoadorItem } from "../../types/bolsas";
import { obterDataHoraLocalInput } from "../../utils/formatters";

interface NovaBolsaFormProps {
  onBolsaCriada: (bolsa: BolsaCreateResponse) => void;
  onCancelar: () => void;
}

function useDoadoresAtivos() {
  const [doadores, setDoadores] = useState<DoadorItem[]>([]);
  const [carregando, setCarregando] = useState(true);
  const [erroDoadores, setErroDoadores] = useState<string | null>(null);

  useEffect(() => {
    let ativo = true;
    listarDoadores()
      .then((res) => {
        if (ativo) setDoadores(res.items);
      })
      .catch((falha: unknown) => {
        if (ativo) {
          setErroDoadores(falha instanceof Error ? falha.message : "Erro ao listar doadores.");
        }
      })
      .finally(() => {
        if (ativo) setCarregando(false);
      });
    return () => {
      ativo = false;
    };
  }, []);

  return { doadores, carregando, erroDoadores };
}

function useNovaBolsaSubmit(onBolsaCriada: (bolsa: BolsaCreateResponse) => void) {
  const [doadorId, setDoadorId] = useState("");
  const [dataColeta, setDataColeta] = useState(() => obterDataHoraLocalInput());
  const [volumeMl, setVolumeMl] = useState("450");
  const [responsavel, setResponsavel] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  async function handleSubmit(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    setErro(null);
    setEnviando(true);
    try {
      const criada = await criarBolsa({
        doador_id: Number(doadorId),
        data_coleta: new Date(dataColeta).toISOString(),
        volume_ml: Number(volumeMl),
        responsavel_coleta: responsavel.trim(),
      });
      onBolsaCriada(criada);
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Erro ao registrar bolsa.");
    } finally {
      setEnviando(false);
    }
  }

  return {
    doadorId,
    setDoadorId,
    dataColeta,
    setDataColeta,
    volumeMl,
    setVolumeMl,
    responsavel,
    setResponsavel,
    enviando,
    erro,
    handleSubmit,
  };
}

function CampoSelectDoador({
  doadores,
  doadorId,
  onChange,
}: {
  doadores: DoadorItem[];
  doadorId: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor="coleta-doador" className="field-label">
        Doador vinculado
      </label>
      <select
        id="coleta-doador"
        className="field-input"
        value={doadorId}
        onChange={(e) => onChange(e.target.value)}
        required
      >
        <option value="">Selecione um doador...</option>
        {doadores.map((d) => (
          <option key={d.id} value={d.id}>
            {d.codigo_doador} — {d.nome} ({d.tipo_sanguineo})
          </option>
        ))}
      </select>
    </div>
  );
}

function CampoDataColeta({
  dataColeta,
  onChange,
}: {
  dataColeta: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor="coleta-data" className="field-label">
        Data e hora da coleta
      </label>
      <input
        id="coleta-data"
        type="datetime-local"
        className="field-input"
        value={dataColeta}
        max={obterDataHoraLocalInput()}
        onChange={(e) => onChange(e.target.value)}
        required
      />
    </div>
  );
}

function CampoVolumeColeta({
  volumeMl,
  onChange,
}: {
  volumeMl: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor="coleta-volume" className="field-label">
        Volume coletado (350–500 ml)
      </label>
      <input
        id="coleta-volume"
        type="number"
        className="field-input"
        min={350}
        max={500}
        value={volumeMl}
        onChange={(e) => onChange(e.target.value)}
        required
      />
    </div>
  );
}

function CampoResponsavel({
  responsavel,
  onChange,
}: {
  responsavel: string;
  onChange: (v: string) => void;
}) {
  return (
    <div className="field-group">
      <label htmlFor="coleta-responsavel" className="field-label">
        Responsável pela coleta
      </label>
      <input
        id="coleta-responsavel"
        type="text"
        className="field-input"
        minLength={3}
        maxLength={120}
        placeholder="Ex.: Enf. Carla Souza (Fictício)"
        value={responsavel}
        onChange={(e) => onChange(e.target.value)}
        required
      />
    </div>
  );
}

function FormularioColeta({
  doadores,
  onBolsaCriada,
}: {
  doadores: DoadorItem[];
  onBolsaCriada: (bolsa: BolsaCreateResponse) => void;
}) {
  const form = useNovaBolsaSubmit(onBolsaCriada);

  return (
    <form className="form-stack" onSubmit={(e) => void form.handleSubmit(e)}>
      <div className="form-grid">
        <CampoSelectDoador
          doadores={doadores}
          doadorId={form.doadorId}
          onChange={form.setDoadorId}
        />
        <CampoDataColeta dataColeta={form.dataColeta} onChange={form.setDataColeta} />
        <CampoVolumeColeta volumeMl={form.volumeMl} onChange={form.setVolumeMl} />
        <CampoResponsavel responsavel={form.responsavel} onChange={form.setResponsavel} />
      </div>
      {form.erro && (
        <div className="feedback feedback--error" role="alert">
          <p className="feedback__detail">{form.erro}</p>
        </div>
      )}
      <div>
        <button type="submit" className="primary-button" disabled={form.enviando}>
          {form.enviando ? "Registrando coleta..." : "Salvar coleta e gerar QR Code"}
        </button>
      </div>
    </form>
  );
}

export function NovaBolsaForm({ onBolsaCriada, onCancelar }: NovaBolsaFormProps) {
  const { doadores, carregando, erroDoadores } = useDoadoresAtivos();

  return (
    <section className="panel-card" aria-labelledby="nova-bolsa-titulo">
      <div className="panel-card__header">
        <h2 id="nova-bolsa-titulo" className="section-subtitle">
          Registrar nova bolsa coletada (US09 / US10)
        </h2>
        <button type="button" className="secondary-button" onClick={onCancelar}>
          Cancelar
        </button>
      </div>
      {carregando ? (
        <p className="feedback feedback--loading" role="status">
          Carregando lista de doadores...
        </p>
      ) : erroDoadores ? (
        <p className="feedback feedback--error" role="alert">
          {erroDoadores}
        </p>
      ) : (
        <FormularioColeta doadores={doadores} onBolsaCriada={onBolsaCriada} />
      )}
    </section>
  );
}
