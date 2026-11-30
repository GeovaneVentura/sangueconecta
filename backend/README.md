# SangueConecta — Backend

API REST do sistema **SangueConecta**, implementada em **Python / FastAPI** seguindo o estilo **Monólito Modular** (ADR-001 e ADR-002).

## Arquitetura Interna

```text
Router (HTTP + validação)
  └──> Service (Regras de negócio)
        └──> Repository (Acesso a dados / SQLAlchemy / PostgreSQL)
```

## Execução Local

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Preencha DATABASE_URL no .env com a string do Neon (nunca commitar o .env)
uvicorn app.main:app --reload --port 8000
```

Após iniciar, teste `http://localhost:8000/health`.

## Qualidade de Código e Testes (Etapa 3)

Instale as dependências de desenvolvimento e execute o **Ruff** (linter + formatter):

```powershell
cd backend
pip install -r requirements-dev.txt
ruff check app
ruff format --check app
```

> As regras de complexidade (`<= 10`), tamanho de função e número máximo de parâmetros (`<= 4`) estão configuradas em [pyproject.toml](./pyproject.toml) e detalhadas em [../AGENTS.md](../AGENTS.md).

## Banco de Dados: Migrations e Seeds (Etapa 4)

1. Certifique-se de que `backend/.env` possui `DATABASE_URL` (string do Neon) e `SEED_USER_PASSWORD` preenchidos.
2. Aplique as migrations e popule os dados fictícios iniciais:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
alembic upgrade head
python -m app.db.seed
```

3. Conferência sugerida no **SQL Editor do Neon**:

```sql
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;
SELECT status, bloqueada, COUNT(*) FROM bolsas_sangue GROUP BY status, bloqueada;
SELECT tipo_sanguineo, COUNT(*) FROM bolsas_sangue WHERE status = 'APTA' AND bloqueada = false GROUP BY tipo_sanguineo;
```

## Deploy no Render (Web Service)

1. No painel do Render: **New Web Service** → conecte o repositório `GeovaneVentura/sangueconecta`.
2. Configurações do serviço:
   - **Name:** `sangueconecta-api`
   - **Region:** `Virginia (US East)` *(mesma região do Neon)*
   - **Root Directory:** `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type:** `Free`
3. Variáveis de ambiente (**Environment Variables**):
   - `APP_ENV`: `production`
   - `DATABASE_URL`: *Connection string* copiada do botão **Connect** no Neon
   - `CORS_ORIGINS`: `http://localhost:5173` *(após publicar na Vercel, atualizar para `https://SEU-APP.vercel.app,http://localhost:5173`)*
   - `JWT_SECRET_KEY`: chave aleatória forte (mínimo 32 caracteres — pode usar o botão **Generate** do Render)
   - `JWT_EXPIRES_MINUTES`: `480` *(8 horas)*
4. Valide acessando `https://SEU-SERVICO.onrender.com/health`.
