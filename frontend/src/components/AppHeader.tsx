import type { AbaNavegacao, PerfilUsuario, UsuarioAutenticado } from "../types/auth";

interface AppHeaderProps {
  usuario: UsuarioAutenticado | null;
  abaAtiva: AbaNavegacao;
  mostrandoStatusDeslogado: boolean;
  onSelecionarAba: (aba: AbaNavegacao) => void;
  onAlternarStatusDeslogado: () => void;
  onSair: () => void;
}

function obterAbasPorPerfil(perfil: PerfilUsuario): { id: AbaNavegacao; rotulo: string }[] {
  if (perfil === "GESTOR") {
    return [
      { id: "estoque", rotulo: "Estoque" },
      { id: "bolsas", rotulo: "Bolsas" },
      { id: "status", rotulo: "Status API" },
    ];
  }
  return [
    { id: "bolsas", rotulo: "Bolsas" },
    { id: "status", rotulo: "Status API" },
  ];
}

function MenuAutenticado({
  usuario,
  abaAtiva,
  onSelecionarAba,
  onSair,
}: Pick<AppHeaderProps, "abaAtiva" | "onSelecionarAba" | "onSair"> & {
  usuario: UsuarioAutenticado;
}) {
  const abas = obterAbasPorPerfil(usuario.perfil);
  return (
    <div className="top-bar__controls">
      <nav aria-label="Navegação principal" className="top-nav">
        {abas.map((aba) => (
          <button
            key={aba.id}
            type="button"
            className={`nav-link${abaAtiva === aba.id ? " nav-link--active" : ""}`}
            aria-current={abaAtiva === aba.id ? "page" : undefined}
            onClick={() => onSelecionarAba(aba.id)}
          >
            {aba.rotulo}
          </button>
        ))}
      </nav>
      <div className="user-pill">
        <span>
          {usuario.nome} · <strong>{usuario.perfil}</strong>
        </span>
        <button type="button" className="nav-link nav-link--logout" onClick={onSair}>
          Sair
        </button>
      </div>
    </div>
  );
}

export function AppHeader({
  usuario,
  abaAtiva,
  mostrandoStatusDeslogado,
  onSelecionarAba,
  onAlternarStatusDeslogado,
  onSair,
}: AppHeaderProps) {
  return (
    <header className="top-bar">
      <div className="top-bar__inner">
        <div className="brand-group">
          <span className="brand-title">SangueConecta</span>
          <span className="brand-badge">
            {usuario ? usuario.hemocentro_nome : "Portal do Hemocentro"}
          </span>
        </div>
        {usuario ? (
          <MenuAutenticado
            usuario={usuario}
            abaAtiva={abaAtiva}
            onSelecionarAba={onSelecionarAba}
            onSair={onSair}
          />
        ) : (
          <button type="button" className="nav-link" onClick={onAlternarStatusDeslogado}>
            {mostrandoStatusDeslogado ? "Voltar ao Login" : "Status API"}
          </button>
        )}
      </div>
    </header>
  );
}
