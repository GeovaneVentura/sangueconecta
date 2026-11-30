# Diagrama Entidade-Relacionamento (DER) — SangueConecta

Este documento materializa a **Etapa 4 (Banco de Dados)** do **SangueConecta**, derivando diretamente das histórias priorizadas (`US28`, `US09`, `US10`, `US11`, `US12`, `US13`, `US15`), dos ADRs (`ADR-001` a `ADR-003`) e do [Modelo de Dados Preliminar](./modelo-dados-preliminar.md).

---

## 1. Diagrama Entidade-Relacionamento (DER)

```mermaid
erDiagram
    HEMOCENTROS {
        int id PK
        varchar nome UK
        varchar cidade
        boolean ativo
        timestamptz criado_em
    }

    USUARIOS {
        int id PK
        int hemocentro_id FK
        varchar nome
        varchar email UK
        varchar senha_hash
        varchar perfil
        boolean ativo
        timestamptz criado_em
    }

    DOADORES {
        int id PK
        varchar codigo_doador UK
        varchar nome
        varchar tipo_sanguineo
        boolean ativo
        timestamptz criado_em
    }

    BOLSAS_SANGUE {
        int id PK
        varchar codigo_unico UK
        int doador_id FK
        int hemocentro_id FK
        int registrado_por_id FK
        varchar tipo_sanguineo
        int volume_ml
        timestamptz data_coleta
        varchar responsavel_coleta
        varchar status
        boolean bloqueada
        timestamptz criado_em
        timestamptz atualizado_em
    }

    TRIAGENS_SOROLOGICAS {
        int id PK
        int bolsa_id FK,UK
        int operador_id FK
        varchar hiv
        varchar hepatite_b
        varchar hepatite_c
        varchar sifilis
        varchar chagas
        varchar resultado_final
        varchar observacoes
        timestamptz realizada_em
    }

    EVENTOS_RASTREABILIDADE {
        int id PK
        int bolsa_id FK
        varchar tipo_evento
        varchar descricao
        jsonb detalhes_json
        int ator_id FK
        varchar ator_nome
        timestamptz ocorrido_em
    }

    PARAMETROS_ESTOQUE {
        int id PK
        int hemocentro_id FK
        varchar tipo_sanguineo
        int nivel_critico
        int nivel_baixo
        timestamptz atualizado_em
    }

    HEMOCENTROS ||--o{ USUARIOS : "vincula"
    HEMOCENTROS ||--o{ BOLSAS_SANGUE : "armazena"
    HEMOCENTROS ||--o{ PARAMETROS_ESTOQUE : "configura"
    DOADORES ||--o{ BOLSAS_SANGUE : "doa"
    USUARIOS ||--o{ BOLSAS_SANGUE : "registra_coleta"
    BOLSAS_SANGUE ||--o| TRIAGENS_SOROLOGICAS : "recebe"
    USUARIOS ||--o{ TRIAGENS_SOROLOGICAS : "realiza_triagem"
    BOLSAS_SANGUE ||--o{ EVENTOS_RASTREABILIDADE : "gera"
    USUARIOS ||--o{ EVENTOS_RASTREABILIDADE : "executa"
```

---

## 2. Chaves, Restrições `CHECK` e Índices

| Tabela | Chaves e Unicidade | Restrições `CHECK` | Índices Criados |
|---|---|---|---|
| `hemocentros` | `PK(id)`, `UQ(nome)` | — | PK + Unique |
| `usuarios` | `PK(id)`, `UQ(email)`, `FK(hemocentro_id)` | `perfil IN ('OPERADOR', 'GESTOR')` | `ix_usuarios_hemocentro_id` |
| `doadores` | `PK(id)`, `UQ(codigo_doador)` | `tipo_sanguineo IN (8 tipos)` | `ix_doadores_nome`, `ix_doadores_tipo_sanguineo` |
| `parametros_estoque` | `PK(id)`, `FK(hemocentro_id)`, `UQ(hemocentro_id, tipo_sanguineo)` | `tipo_sanguineo IN (8 tipos)`, `nivel_critico >= 0`, `nivel_baixo > nivel_critico` | PK + Unique composta |
| `bolsas_sangue` | `PK(id)`, `UQ(codigo_unico)`, `FK(doador_id, hemocentro_id, registrado_por_id)` | `tipo_sanguineo IN (8 tipos)`, `volume_ml BETWEEN 350 AND 500`, `status IN ('COLETADA','APTA','DESCARTADA')`, `status <> 'DESCARTADA' OR bloqueada = true` | `ix_bolsas_sangue_doador_id`, `ix_bolsas_estoque(hemocentro_id, status, bloqueada, tipo_sanguineo)` |
| `triagens_sorologicas` | `PK(id)`, `UQ(bolsa_id)`, `FK(bolsa_id, operador_id)` | 5 marcadores `IN ('NEGATIVO','POSITIVO')`, `resultado_final IN ('APTA','DESCARTADA')` | `ix_triagens_sorologicas_operador_id` |
| `eventos_rastreabilidade` | `PK(id)`, `FK(bolsa_id, ator_id)` | `tipo_evento IN ('COLETA_REGISTRADA','TRIAGEM_APROVADA','DESCARTE_AUTOMATICO')` | `ix_eventos_bolsa_cronologico(bolsa_id, ocorrido_em, id)` |

---

## 3. Justificativas das Decisões de Modelagem

1. **`VARCHAR + CHECK` em vez de `ENUM` nativo do PostgreSQL:** facilita futuras evoluções de status (ex.: `"UTILIZADA"` na US14 ou novos eventos) via migrations simples sem bloqueios de `ALTER TYPE` e mantém compatibilidade direta com SQLite nos testes `pytest`.
2. **Invariante de descarte garantida no banco (`status <> 'DESCARTADA' OR bloqueada = true`):** além da regra no `service.py`, a própria constraint `CHECK` impede que qualquer bug ou escrita acidental crie uma bolsa descartada e desbloqueada (`US13`).
3. **`UNIQUE(bolsa_id)` em `triagens_sorologicas`:** garante no nível de dados que uma bolsa não receba duas triagens simultâneas em caso de cliques duplos ou requisições concorrentes (`US11`).
4. **Snapshot de `tipo_sanguineo` na bolsa e `ator_nome` no evento:** preserva o histórico auditável exatamente como ocorreu no momento da coleta/evento (`US12`), mesmo que cadastros auxiliares mudem no futuro, evitando `JOIN`s desnecessários ao exibir a linha do tempo.
5. **`JSONB` em `eventos_rastreabilidade.detalhes_json`:** permite registrar metadados específicos por tipo de evento (volume na coleta, lista de marcadores positivos no descarte) sem proliferar colunas nulas.
6. **`ON DELETE RESTRICT` em todas as FKs:** impede exclusões em cascata que destruiriam a trilha de auditoria exigida pela `US12` e `US13`.
7. **Índice composto `ix_bolsas_estoque`:** cobre diretamente a consulta `WHERE hemocentro_id = ? AND status = 'APTA' AND bloqueada = false GROUP BY tipo_sanguineo` da `US15`.

---

## 4. Riscos Identificados e Mitigações

| Risco | Impacto | Mitigação Aplicada |
|---|---|---|
| **Condição de corrida na triagem simultânea** | Dois operadores tentam triar a mesma bolsa ao mesmo tempo | `UNIQUE(bolsa_id)` em `triagens_sorologicas` + transação ACID com checagem de estado no `service.py`. |
| **Lentidão na consulta do painel de estoque (`US15`)** | `COUNT/GROUP BY` sobre `bolsas_sangue` degradar com crescimento da base | Índice composto `ix_bolsas_estoque(hemocentro_id, status, bloqueada, tipo_sanguineo)` alinhado ao filtro exato da consulta. |
| **Ordenação ambígua na linha do tempo (`US12`)** | Dois eventos com o mesmo timestamp aparecerem fora de ordem | Índice composto `ix_eventos_bolsa_cronologico(bolsa_id, ocorrido_em, id)` e ordenação explícita por `(ocorrido_em ASC, id ASC)`. |
| **Desalinhamento do snapshot `tipo_sanguineo` / `ator_nome`** | Divergência se o nome de usuário ou tipo do doador fosse editado depois | No MVP, `doadores.tipo_sanguineo` é imutável e `ator_nome` representa o registro histórico no instante do evento. |
| **Latência de reaquecimento (*scale-to-zero* do Neon)** | Primeira query após ociosidade demorar alguns segundos | `pool_pre_ping=True` configurado no SQLAlchemy para descartar conexões encerradas pelo Neon antes de reutilizar. |

---

## 5. Revisão de Privacidade (LGPD)

- **Minimização estrita de dados pessoais:** a tabela `doadores` armazena apenas `codigo_doador`, `nome` e `tipo_sanguineo`. Dados pessoais sensíveis ou desnecessários para o escopo (`CPF`, `RG`, `endereço`, `e-mail`, `telefone`, `data_nascimento`) **não** foram incluídos no esquema.
- **Dados 100% fictícios:** os *seeds* utilizam apenas nomes fictícios (`"(Fictício)"`) e domínios locais (`.local`), e nenhuma senha em texto plano é persistida ou versionada (`bcrypt` em `usuarios.senha_hash` lido de variável de ambiente).

---

## 6. Rastreabilidade Histórias × Esquema

| História | Dados Lidos / Gravados | Onde São Armazenados |
|---|---|---|
| **US28** (Login e RBAC) | E-mail, hash de senha, perfil (`OPERADOR` \| `GESTOR`), hemocentro | `usuarios`, `hemocentros` |
| **US09** (Registro de coleta) | Doador, data/hora coleta, volume (350–500 ml), responsável, status `"COLETADA"` | `doadores`, `bolsas_sangue`, `eventos_rastreabilidade` (`COLETA_REGISTRADA`) |
| **US10** (Código único e QR Code) | `codigo_unico` (`SC-YYYYMMDD-XXXXXX`) | `bolsas_sangue.codigo_unico` (único e indexado) |
| **US11 / US13** (Triagem e descarte automático) | 5 marcadores sorológicos, resultado (`APTA` \| `DESCARTADA`), `bloqueada`, auditoria | `triagens_sorologicas`, `bolsas_sangue`, `eventos_rastreabilidade` |
| **US12** (Linha do tempo imutável) | Tipo do evento, descrição, detalhes JSON, ator, data/hora | `eventos_rastreabilidade` |
| **US15** (Painel de estoque) | Contagem de bolsas `APTA` não bloqueadas × limiares crítico/baixo por tipo | `bolsas_sangue` + `parametros_estoque` |
