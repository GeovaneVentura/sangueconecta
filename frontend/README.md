# SangueConecta — Frontend

Aplicação web SPA (Single Page Application) do sistema **SangueConecta**, construída com **React + Vite + TypeScript**.

## Arquitetura Interna Planejada

- **Telas e Componentes:** Interfaces organizadas por fluxo de usuário (Login, Registro/Rastreamento/Triagem de Bolsas e Painel de Estoque).
- **Camada de Serviços:** Toda comunicação HTTP com o backend ocorre exclusivamente por uma camada de serviços dedicada (usando a URL configurada por variável de ambiente), nunca diretamente dentro de componentes visuais.
- **UX e Acessibilidade:** Tratamento explícito de estados de carregamento (incluindo *cold start* do Render), erro e lista vazia, com rótulos acessíveis e navegação por teclado.
- **Linter/Formatter:** ESLint + Prettier.

> **Status:** Estrutura reservada na Etapa 1. O esqueleto ambulante (página consumindo `GET /health` na Vercel) será implementado na **Etapa 2**.
