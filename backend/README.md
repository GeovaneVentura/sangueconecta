# SangueConecta — Backend

API REST do sistema **SangueConecta**, implementada em **Python 3.11+ / FastAPI** seguindo o estilo **Monólito Modular** (ADR-001 e ADR-002).

## Arquitetura Interna Planejada

O código será organizado por módulos de domínio com fronteiras claras e separação estrita em camadas:

```text
Router (Controller / HTTP + validação Pydantic)
  └──> Service (Regras de negócio e controle transacional)
        └──> Repository (Acesso a dados / SQLAlchemy / PostgreSQL)
```

- **Regras:** Nenhuma regra de negócio nos routers e nenhuma consulta SQL fora da camada de repositórios.
- **Linter/Formatter:** `ruff`
- **Testes:** `pytest` + `httpx`
- **Migrations:** `alembic`

> **Status:** Estrutura reservada na Etapa 1. O esqueleto ambulante (`GET /health` com `SELECT 1`, CORS e variáveis de ambiente) será implementado na **Etapa 2**.
