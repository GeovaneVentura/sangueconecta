import { useCallback, useEffect, useState } from "react";
import { checkHealth, type HealthResponse } from "./services/healthService";

type HealthState =
  | { status: "loading" }
  | { status: "ok"; data: HealthResponse; elapsedMs: number }
  | { status: "error"; message: string };

function formatDuration(elapsedMs: number): string {
  if (elapsedMs >= 1000) {
    return `${(elapsedMs / 1000).toFixed(1).replace(".", ",")} s`;
  }
  return `${elapsedMs} ms`;
}

export function App() {
  const [state, setState] = useState<HealthState>({ status: "loading" });

  const runHealthCheck = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const result = await checkHealth();
      setState({
        status: "ok",
        data: result.data,
        elapsedMs: result.elapsedMs,
      });
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Não foi possível consultar a API.";
      setState({ status: "error", message });
    }
  }, []);

  useEffect(() => {
    void runHealthCheck();
  }, [runHealthCheck]);

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="top-bar__inner">
          <span className="brand-title">SangueConecta</span>
          <span className="brand-badge">Etapa 2 · Esqueleto Ambulante</span>
        </div>
      </header>

      <main className="main-content">
        <section className="status-card" aria-labelledby="health-heading">
          <h1 id="health-heading" className="card-title">
            Verificação de Conectividade Ponta a Ponta
          </h1>
          <p className="card-subtitle">
            Frontend (Vercel) → API FastAPI (Render) → PostgreSQL (Neon)
          </p>

          {state.status === "loading" && (
            <div className="feedback feedback--loading" role="status" aria-live="polite">
              <p className="feedback__headline">Conectando à API...</p>
              <p className="feedback__detail">
                No plano gratuito do Render, a primeira requisição após hibernação pode levar
                cerca de 1 minuto.
              </p>
            </div>
          )}

          {state.status === "ok" && (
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
          )}

          {state.status === "error" && (
            <div className="feedback feedback--error" role="alert">
              <p className="feedback__headline">Falha ao verificar status</p>
              <p className="feedback__detail">{state.message}</p>
            </div>
          )}

          <div className="actions-row">
            <button
              type="button"
              className="primary-button"
              onClick={() => void runHealthCheck()}
              disabled={state.status === "loading"}
            >
              {state.status === "loading" ? "Verificando..." : "Verificar novamente"}
            </button>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;
