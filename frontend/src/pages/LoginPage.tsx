import { type FormEvent, useState } from "react";
import type { LoginPayload, UsuarioAutenticado } from "../types/auth";

interface LoginPageProps {
  onEntrar: (payload: LoginPayload) => Promise<UsuarioAutenticado>;
}

interface CampoLoginProps {
  id: string;
  rotulo: string;
  tipo: "email" | "password";
  valor: string;
  onAlterar: (valor: string) => void;
  autoComplete: string;
  placeholder?: string;
  minLength?: number;
}

function CampoLogin(props: CampoLoginProps) {
  return (
    <div className="field-group">
      <label htmlFor={props.id} className="field-label">
        {props.rotulo}
      </label>
      <input
        id={props.id}
        type={props.tipo}
        className="field-input"
        value={props.valor}
        onChange={(e) => props.onAlterar(e.target.value)}
        placeholder={props.placeholder}
        autoComplete={props.autoComplete}
        minLength={props.minLength}
        required
      />
    </div>
  );
}

function FeedbackLogin({ enviando, erro }: { enviando: boolean; erro: string | null }) {
  return (
    <>
      {enviando && (
        <div className="feedback feedback--loading" role="status" aria-live="polite">
          <p className="feedback__detail">
            Autenticando... No plano gratuito do Render, a primeira requisição após hibernação pode
            levar até 1 minuto.
          </p>
        </div>
      )}
      {erro && (
        <div className="feedback feedback--error" role="alert">
          <p className="feedback__detail">{erro}</p>
        </div>
      )}
    </>
  );
}

function AvisoContasDemo() {
  return (
    <aside className="demo-box" aria-label="Perfis fictícios de demonstração">
      <p className="demo-box__title">Contas fictícias de acesso (ambiente acadêmico)</p>
      <ul className="demo-box__list">
        <li>
          <strong>Operador:</strong> <code>operador@hemocentro.local</code>
        </li>
        <li>
          <strong>Gestor:</strong> <code>gestor@hemocentro.local</code>
        </li>
      </ul>
    </aside>
  );
}

function useLoginSubmit(onEntrar: (payload: LoginPayload) => Promise<UsuarioAutenticado>) {
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);

  async function handleSubmit(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    setErro(null);
    setEnviando(true);
    try {
      await onEntrar({ email: email.trim(), senha });
    } catch (falha) {
      setErro(falha instanceof Error ? falha.message : "Não foi possível realizar o login.");
    } finally {
      setEnviando(false);
    }
  }

  return { email, setEmail, senha, setSenha, enviando, erro, handleSubmit };
}

export function LoginPage({ onEntrar }: LoginPageProps) {
  const { email, setEmail, senha, setSenha, enviando, erro, handleSubmit } =
    useLoginSubmit(onEntrar);

  return (
    <section className="status-card login-card" aria-labelledby="login-heading">
      <h1 id="login-heading" className="card-title">
        Acesso ao SangueConecta
      </h1>
      <p className="card-subtitle">
        Entre com suas credenciais institucionais para rastreabilidade de bolsas e estoque.
      </p>
      <form className="form-stack" onSubmit={(e) => void handleSubmit(e)}>
        <CampoLogin
          id="login-email"
          rotulo="E-mail institucional"
          tipo="email"
          valor={email}
          onAlterar={setEmail}
          autoComplete="username"
          placeholder="operador@hemocentro.local"
        />
        <CampoLogin
          id="login-senha"
          rotulo="Senha"
          tipo="password"
          valor={senha}
          onAlterar={setSenha}
          autoComplete="current-password"
          minLength={6}
        />
        <FeedbackLogin enviando={enviando} erro={erro} />
        <button type="submit" className="primary-button" disabled={enviando}>
          {enviando ? "Entrando..." : "Entrar"}
        </button>
      </form>
      <AvisoContasDemo />
    </section>
  );
}
