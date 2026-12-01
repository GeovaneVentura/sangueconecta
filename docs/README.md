# Pacote de Contexto — SangueConecta

Este diretório centraliza todo o conhecimento de requisitos, arquitetura, decisões técnicas, modelo de dados e contrato de API do **SangueConecta**, servindo como fonte única de verdade para a equipe e para as ferramentas de IA durante a construção do protótipo.

## 1. Visão Geral do Sistema e Recorte do Protótipo

O **SangueConecta** é um sistema de gestão de doações e rastreamento completo de bolsas de sangue entre hemocentros e hospitais de uma mesma rede.

Para o protótipo implantado desta atividade prática, o grupo priorizou o **núcleo de rastreabilidade da bolsa e monitoramento de estoque (Opção A)**, abrangendo as histórias *Must have* que exercitam transações ACID, integridade auditável e controle de acesso por perfil:

- **US28:** Autenticação e controle de acesso por perfil (`OPERADOR` e `GESTOR`)
- **US09 + US10:** Registro de coleta de bolsa vinculada ao doador e geração de código único com QR Code
- **US11 + US13:** Registro da triagem sorológica com aprovação (`APTA`) ou descarte automático com bloqueio e auditoria (`DESCARTADA`)
- **US12:** Visualização da linha do tempo cronológica e imutável da bolsa
- **US15:** Painel de estoque atual segregado por tipo sanguíneo com classificação visual (`CRITICO`, `BAIXO`, `NORMAL`)

## 2. Guia de Leitura (em ordem recomendada)

1. [**Histórias de Usuário e Critérios de Aceite**](./historias-usuario.md) — Escopo detalhado do protótipo (critérios Dado/Quando/Então), mapeamento de wireframes e visão do backlog completo dos 8 épicos.
2. **Decisões Arquiteturais (ADRs):**
   - [**ADR-001 — Estilo Arquitetural do MVP**](./adrs/ADR-001-estilo-arquitetural.md) (Monólito Modular com banco relacional único)
   - [**ADR-002 — Stack Tecnológica e Persistência**](./adrs/ADR-002-stack-tecnologica-e-persistencia.md) (Python/FastAPI, SQLAlchemy/Alembic, PostgreSQL Neon, React/Vite)
   - [**ADR-003 — Autenticação, RBAC e LGPD**](./adrs/ADR-003-autenticacao-rbac-e-lgpd.md) (JWT, bcrypt, matriz de permissões e minimização de dados)
3. [**Arquitetura C4 (Níveis 1, 2 e 3)**](./arquitetura-c4.md) — Diagramas de Contexto, Contêineres e Componentes alinhados à stack escolhida.
4. [**Modelo de Dados Preliminar**](./modelo-dados-preliminar.md) — Modelo conceitual do domínio e mapeamento preliminar das entidades.
5. [**Diagrama Entidade-Relacionamento (DER)**](./diagrama-er.md) — Esquema relacional final (7 tabelas), justificativas, riscos e revisão LGPD (Etapa 4).
6. [**Contrato da API REST**](./contrato-api.md) — Especificação completa de endpoints (entrada, saída, validações, erros padronizados) e matriz de consistência com as histórias (esquema exportado em [`openapi.json`](./openapi.json)).
7. [**Guia de Código e Regras para IA**](../AGENTS.md) — Regras verificáveis de arquitetura, limites de complexidade/tamanho, tratamento de erros, testes e template fixo de prompt.
8. [**Registro de Uso de IA**](./registro-uso-ia.md) — Histórico transparente de ferramentas, planos, prompts, verificações e ajustes manuais.
9. [**Relatório de Integração e Testes**](./relatorio-testes.md) — Evidências da suíte `pytest` (23 testes), auditoria arquitetural, validação das URLs publicadas e roteiro E2E.
10. [**Retrospectiva sobre o Uso de IA**](./retrospectiva-uso-ia.pdf) ([versão Markdown](./retrospectiva-uso-ia.md)) — Análise crítica das 6 perguntas da Etapa 7.

## 3. O que Está Dentro vs. Fora do Escopo do Protótipo

| Item | Status no Protótipo | Observação |
|---|---|---|
| Autenticação JWT e perfis `OPERADOR` e `GESTOR` (US28) | **Dentro** | Controle de acesso via RBAC na API e rotas protegidas no frontend |
| Cadastro e triagem de bolsas de sangue + QR Code em tela (US09, US10, US11, US13) | **Dentro** | QR Code renderizado no navegador (sem impressão física em hardware) |
| Linha do tempo imutável da bolsa (US12) | **Dentro** | Log *append-only* de eventos auditáveis |
| Painel de estoque por tipo sanguíneo (US15) | **Dentro** | Contagem de bolsas `APTA` com limiares pré-configurados por seed |
| Seleção de doadores pré-cadastrados (apoio à US09) | **Dentro** | Doadores fictícios populados via seed (sem auto-cadastro nesta fase) |
| Cadastro/agendamento de doadores e triagem preliminar (E1, E2) | **Fora** | Previstos no backlog completo para incrementos futuros |
| Registro de transfusão em hospital (US14) e solicitações/transferências (E5) | **Fora** | Previstos para incrementos futuros |
| `Worker de Alertas` e `Serviço de Notificação` externo (e-mail/push, E6) | **Fora** | Alertas em tela baseados em limiares substituem o envio assíncrono no MVP |
| Relatórios exportáveis PDF/CSV (E7), geolocalização (US05) e administração de unidades (US27) | **Fora** | Previstos para incrementos futuros |
