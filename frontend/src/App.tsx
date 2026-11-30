import { useEffect, useState } from "react";
import { AppHeader } from "./components/AppHeader";
import { useAuth } from "./hooks/useAuth";
import { LoginPage } from "./pages/LoginPage";
import { StatusPage } from "./pages/StatusPage";
import type { AbaNavegacao, LoginPayload, UsuarioAutenticado } from "./types/auth";

function ModuloPlaceholder({ titulo, descricao }: { titulo: string; descricao: string }) {
  return (
    <section className="status-card">
      <h1 className="card-title">{titulo}</h1>
      <p className="card-subtitle">{descricao}</p>
    </section>
  );
}

function ConteudoAutenticado({
  usuario,
  abaAtiva,
}: {
  usuario: UsuarioAutenticado;
  abaAtiva: AbaNavegacao;
}) {
  if (abaAtiva === "status") {
    return <StatusPage />;
  }
  if (abaAtiva === "estoque" && usuario.perfil === "GESTOR") {
    return (
      <ModuloPlaceholder
        titulo="Painel de Estoque por Tipo Sanguíneo"
        descricao="Tela de estoque será conectada ao endpoint GET /api/v1/estoque no próximo incremento."
      />
    );
  }
  return (
    <ModuloPlaceholder
      titulo="Registro e Rastreabilidade de Bolsas"
      descricao="Fluxo de coleta, QR Code, triagem sorológica e linha do tempo será conectado no próximo incremento."
    />
  );
}

function TelaCarregandoSessao() {
  return (
    <div className="app-shell">
      <main className="main-content">
        <div className="status-card" role="status" aria-live="polite">
          <p className="feedback__headline">Restaurando sessão...</p>
        </div>
      </main>
    </div>
  );
}

function ConteudoPublico({
  mostrandoStatusDeslogado,
  onEntrar,
}: {
  mostrandoStatusDeslogado: boolean;
  onEntrar: (payload: LoginPayload) => Promise<UsuarioAutenticado>;
}) {
  return mostrandoStatusDeslogado ? <StatusPage /> : <LoginPage onEntrar={onEntrar} />;
}

export function App() {
  const { usuario, carregandoSessao, entrar, sair } = useAuth();
  const [abaAtiva, setAbaAtiva] = useState<AbaNavegacao>("bolsas");
  const [mostrandoStatusDeslogado, setMostrandoStatusDeslogado] = useState(false);

  useEffect(() => {
    if (usuario) {
      setAbaAtiva(usuario.perfil === "GESTOR" ? "estoque" : "bolsas");
      setMostrandoStatusDeslogado(false);
    }
  }, [usuario]);

  if (carregandoSessao) {
    return <TelaCarregandoSessao />;
  }

  return (
    <div className="app-shell">
      <AppHeader
        usuario={usuario}
        abaAtiva={abaAtiva}
        mostrandoStatusDeslogado={mostrandoStatusDeslogado}
        onSelecionarAba={setAbaAtiva}
        onAlternarStatusDeslogado={() => setMostrandoStatusDeslogado((atual) => !atual)}
        onSair={sair}
      />
      <main className="main-content">
        {usuario ? (
          <ConteudoAutenticado usuario={usuario} abaAtiva={abaAtiva} />
        ) : (
          <ConteudoPublico mostrandoStatusDeslogado={mostrandoStatusDeslogado} onEntrar={entrar} />
        )}
      </main>
    </div>
  );
}

export default App;
