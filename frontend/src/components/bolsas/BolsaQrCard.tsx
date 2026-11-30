import { QRCodeSVG } from "qrcode.react";
import type { BolsaDetalhe } from "../../types/bolsas";
import { formatarDataHora, rotuloStatusBolsa } from "../../utils/formatters";

function DadosBolsaGrid({ detalhe }: { detalhe: BolsaDetalhe }) {
  return (
    <dl className="detail-grid">
      <div>
        <dt>Código único</dt>
        <dd className="bag-code">{detalhe.codigo_unico}</dd>
      </div>
      <div>
        <dt>Tipo sanguíneo</dt>
        <dd>{detalhe.tipo_sanguineo}</dd>
      </div>
      <div>
        <dt>Volume</dt>
        <dd>{detalhe.volume_ml} ml</dd>
      </div>
      <div>
        <dt>Doador</dt>
        <dd>{detalhe.doador_nome}</dd>
      </div>
      <div>
        <dt>Coleta em</dt>
        <dd>{formatarDataHora(detalhe.data_coleta)}</dd>
      </div>
      <div>
        <dt>Responsável</dt>
        <dd>{detalhe.responsavel_coleta}</dd>
      </div>
    </dl>
  );
}

export function BolsaQrCard({ detalhe }: { detalhe: BolsaDetalhe }) {
  return (
    <section className="qr-card" aria-labelledby="bolsa-detalhe-titulo">
      <div className="qr-card__info">
        <div className="qr-card__header">
          <h2 id="bolsa-detalhe-titulo" className="card-title">
            {detalhe.codigo_unico}
          </h2>
          <span className={`badge badge--${detalhe.status.toLowerCase()}`}>
            {rotuloStatusBolsa(detalhe.status)}
            {detalhe.bloqueada ? " · Bloqueada" : ""}
          </span>
        </div>
        <DadosBolsaGrid detalhe={detalhe} />
        <button type="button" className="secondary-button no-print" onClick={() => window.print()}>
          Imprimir etiqueta
        </button>
      </div>
      <div className="qr-card__code" aria-label={`QR Code da bolsa ${detalhe.codigo_unico}`}>
        <QRCodeSVG value={detalhe.codigo_unico} size={136} level="M" />
        <span className="qr-caption">{detalhe.codigo_unico}</span>
      </div>
    </section>
  );
}
