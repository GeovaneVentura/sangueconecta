# Modelo de Dados Preliminar — SangueConecta

Este documento preserva o **modelo conceitual do domínio** levantado na Engenharia de Requisitos e detalha o **mapeamento preliminar das entidades** que darão origem às *migrations* e ao Diagrama Entidade-Relacionamento (DER) completo na Etapa 4.

---

## 1. Modelo Conceitual do Domínio (Entrega Anterior)

O domínio completo do SangueConecta relaciona doadores, bolsas coletadas, hemocentros, transferências entre hemocentros e solicitações de hospitais:

```mermaid
erDiagram
    DOADOR ||--o{ BOLSA_SANGUE : "doa"
    HEMOCENTRO ||--o{ BOLSA_SANGUE : "armazena"
    HEMOCENTRO ||--o{ TRANSFERENCIA : "realiza"
    HEMOCENTRO ||--o{ SOLICITACAO : "atende"
    HOSPITAL ||--o{ SOLICITACAO : "envia"
```

> **Regra central identificada:** uma bolsa é sempre rastreável até seu doador e até o hemocentro/hospital onde foi movimentada ou utilizada.

---

## 2. Mapeamento Preliminar para o Escopo do Protótipo (Etapa 4)

Considerando o recorte priorizado (**US28, US09, US10, US11, US12, US13, US15**), o esquema relacional inicial no PostgreSQL (Neon) será derivado em **7 tabelas**:

```mermaid
erDiagram
    HEMOCENTROS ||--o{ USUARIOS : "vincula"
    HEMOCENTROS ||--o{ BOLSAS_SANGUE : "mantem"
    HEMOCENTROS ||--o{ PARAMETROS_ESTOQUE : "configura"
    DOADORES ||--o{ BOLSAS_SANGUE : "origina"
    USUARIOS ||--o{ BOLSAS_SANGUE : "registra_coleta"
    BOLSAS_SANGUE ||--o| TRIAGENS_SOROLOGICAS : "possui"
    USUARIOS ||--o{ TRIAGENS_SOROLOGICAS : "registra_triagem"
    BOLSAS_SANGUE ||--o{ EVENTOS_RASTREABILIDADE : "gera_historico"
    USUARIOS ||--o{ EVENTOS_RASTREABILIDADE : "executa"
```

### Detalhamento Preliminar por Tabela e História Atendida

| Tabela | Campos Principais Previstos | Histórias que Lêem / Gravam | Observações e LGPD |
|---|---|---|---|
| `hemocentros` | `id`, `nome`, `cidade`, `ativo`, `criado_em` | US28, US09, US15 | Base para isolar estoque e operações por unidade da rede. |
| `usuarios` | `id`, `hemocentro_id`, `nome`, `email`, `senha_hash`, `perfil` (`OPERADOR` \| `GESTOR`), `ativo`, `criado_em` | US28, US09, US11, US12 | Senha sempre com hash `bcrypt`; e-mail único. |
| `doadores` | `id`, `codigo_doador`, `nome`, `tipo_sanguineo`, `ativo`, `criado_em` | US09 | **LGPD:** apenas dados fictícios mínimos (sem CPF real, endereço ou telefone no protótipo). |
| `bolsas_sangue` | `id`, `codigo_unico` (`SC-YYYYMMDD-XXXXXX`), `doador_id`, `hemocentro_id`, `registrado_por_id`, `tipo_sanguineo`, `volume_ml`, `data_coleta`, `responsavel_coleta`, `status` (`COLETADA` \| `APTA` \| `DESCARTADA`), `bloqueada` (`bool`), `criado_em`, `atualizado_em` | US09, US10, US11, US13, US15 | `tipo_sanguineo` gravado na bolsa garante integridade histórica; índices em `codigo_unico` e `(hemocentro_id, status, tipo_sanguineo)`. |
| `triagens_sorologicas` | `id`, `bolsa_id` (unique), `operador_id`, `hiv`, `hepatite_b`, `hepatite_c`, `sifilis`, `chagas`, `resultado_final` (`APTA` \| `DESCARTADA`), `observacoes`, `realizada_em` | US11, US13 | Relação `1:1` com `bolsas_sangue` no protótipo; impede duplicidade de triagem via `UNIQUE(bolsa_id)`. |
| `eventos_rastreabilidade` | `id`, `bolsa_id`, `tipo_evento`, `descricao`, `detalhes_json`, `ator_id`, `ator_nome`, `ocorrido_em` | US09, US11, US12, US13 | Tabela *append-only* (imutável). Ordenação garantida por `(ocorrido_em ASC, id ASC)`. |
| `parametros_estoque` | `id`, `hemocentro_id`, `tipo_sanguineo`, `nivel_critico`, `nivel_baixo`, `atualizado_em` | US15 | `UNIQUE(hemocentro_id, tipo_sanguineo)`. Populada via *seed* para os 8 tipos sanguíneos. |

---

## 3. Verificação: Toda Informação das Histórias Tem Onde Ser Guardada?

- **US28 (Login e RBAC):** coberta por `usuarios` (`email`, `senha_hash`, `perfil`, `hemocentro_id`).
- **US09 (Coleta vinculada ao doador):** coberta por `doadores` + `bolsas_sangue` (`doador_id`, `data_coleta`, `volume_ml`, `responsavel_coleta`, `status = 'COLETADA'`).
- **US10 (Código único para QR):** coberto por `bolsas_sangue.codigo_unico` (único e indexado).
- **US11 e US13 (Triagem, descarte automático, bloqueio e auditoria):** cobertos por `triagens_sorologicas` (5 marcadores) + `bolsas_sangue` (`status`, `bloqueada`) + `eventos_rastreabilidade` (`DESCARTE_AUTOMATICO`).
- **US12 (Linha do tempo cronológica):** coberta por `eventos_rastreabilidade` (`bolsa_id`, `tipo_evento`, `descricao`, `detalhes_json`, `ator_nome`, `ocorrido_em`).
- **US15 (Estoque por tipo sanguíneo com níveis):** coberta por agregação em `bolsas_sangue` (`status = 'APTA' AND bloqueada = false`) cruzada com `parametros_estoque`.
