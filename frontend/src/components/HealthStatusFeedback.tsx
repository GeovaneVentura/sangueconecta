import type { HealthResponse } from "../services/healthService";

export type HealthState =
  | { status: "loading" }
  | { status: "ok"; data: HealthResponse; elapsedMs: number }
  | { status: "error"; message: string };

function formatDuration(elapsedMs: number): string {
  if (elapsedMs >= 1000) {
    return `${(elapsedMs / 1000).toFixed(1).replace(".", ",")} s`;
  }
  return `${elapsedMs} ms`;
}

interface HealthStatusFeedbackProps {
  state: HealthState;
}

export function HealthStatusFeedback({ state }: HealthStatusFeedbackProps) {
  if (state.status === "loading") {
    return (
      <div className="feedback feedback--loading" role="status" aria-live="polite">
        <p className="feedback__headline">Conectando à API...</p>
        <p className="feedback__detail">
          No plano gratuito do Render, a primeira requisição após hibernação pode levar cerca de 1
          minuto.
        </p>
      </div>
    );
  }

  if (state.status === "error") {
    return (
      <div className="feedback feedback--error" role="alert">
        <p className="feedback__headline">Falha ao verificar status</p>
        <p className="feedback__detail">{state.message}</p>
      </div>
    );
  }

  return (
    <div className="feedback feedback--ok" role="status" aria-live="polite">
      <p className="feedback__headline">API OK · Banco OK</p>
      <dl className="metrics-list">
        <div className="metric-item">
          <dt>API</dt>
          <dd>{state.data.api.toUpperCase()}</dd>
        </div>
        <div className="metric-item">
          <dt>Banco</dt>
          <dd>{state.data.database.toUpperCase()}</dd>
        </div>
        <div className="metric-item">
          <dt>Tempo de resposta</dt>
          <dd>{formatDuration(state.elapsedMs)}</dd>
        </div>
      </dl>
    </div>
  );
}
