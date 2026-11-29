import { AppHeader } from "./components/AppHeader";
import { HealthStatusFeedback } from "./components/HealthStatusFeedback";
import { useHealthCheck } from "./hooks/useHealthCheck";

export function App() {
  const { state, runHealthCheck } = useHealthCheck();

  return (
    <div className="app-shell">
      <AppHeader />

      <main className="main-content">
        <section className="status-card" aria-labelledby="health-heading">
          <h1 id="health-heading" className="card-title">
            Verificação de Conectividade Ponta a Ponta
          </h1>
          <p className="card-subtitle">
            Frontend (Vercel) → API FastAPI (Render) → PostgreSQL (Neon)
          </p>

          <HealthStatusFeedback state={state} />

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
