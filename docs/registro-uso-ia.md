# Registro de Uso de IA — SangueConecta

Este arquivo registra de forma transparente e contínua todas as interações relevantes com ferramentas de IA durante o desenvolvimento do protótipo, seguindo o modelo oficial do Apêndice da atividade.

> **Instrução para a equipe (Alex, Geovane e Washington):** Preencham uma nova linha para cada interação relevante realizada em qualquer ferramenta (chat, IDE ou agente). Confirmem e ajustem o campo **Ferramenta (plano)** caso estejam usando plano gratuito ou pago, e nunca colem senhas, tokens, strings de conexão ou dados pessoais reais nos prompts.

## Tabela de Registro

| Data | Ferramenta (plano) | Etapa | Prompt (resumo) | Resultado e verificação | Ajustes manuais |
|---|---|---|---|---|---|
| 28/11 | Antigravity (Claude Opus / verificar plano) | Planejamento inicial | Analisar o PDF da atividade prática e listar etapas, entregáveis, critérios e pontos de atenção. | Gerou resumo estruturado das 8 etapas e identificou inconsistência no enunciado entre a visão geral (8 etapas) e o detalhamento (7 etapas, sem detalhar Integração e testes). | Grupo revisou o diagnóstico e confirmou que as entregas anteriores existiam em PDFs externos. |
| 28/11 | Antigravity (Gemini / verificar plano) | 1. Pacote de contexto | Verificar aderência das entregas anteriores (Requisitos e Projeto Arquitetural do SangueConecta), avaliar viabilidade de stack em Python e definir recorte do protótipo. | Confirmou completude dos insumos, recomendou FastAPI + React + PostgreSQL, apontou necessidade de ADR-002 e ADR-003 e sugeriu recorte Opção A (US28, US09, US10, US11, US12, US13, US15). | Grupo aprovou a stack Python/FastAPI e o recorte Opção A. |
| 28/11 | Antigravity (Gemini / verificar plano) | 1. Pacote de contexto | Estruturar repositório (`/docs`, `/backend`, `/frontend`, `README.md`, `.gitignore`) e gerar pacote de contexto completo em `/docs` (histórias refinadas, ADRs 001–003, C4 atualizado, modelo preliminar e contrato da API com revisão de consistência). | Criou toda a documentação inicial e identificou na revisão de contrato a necessidade dos endpoints de apoio `GET /api/v1/doadores`, `GET /api/v1/auth/me` e `GET /api/v1/bolsas`. | *Pendente revisão final pelo grupo antes do commit da Etapa 1.* |
