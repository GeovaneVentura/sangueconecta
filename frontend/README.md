# SangueConecta — Frontend

Aplicação web SPA do sistema **SangueConecta**, construída com **React + Vite + TypeScript**.

## Arquitetura Interna

- `src/types/`: tipos TypeScript alinhados aos contratos da API (`auth.ts`, `bolsas.ts`, `estoque.ts`).
- `src/services/`: **única camada** autorizada a chamar a API HTTP:
  - `apiClient.ts`: cliente HTTP centralizado que lê exclusivamente `VITE_API_URL`, injeta JWT e normaliza o envelope de erro da API.
  - `tokenStorage.ts`: armazenamento e limpeza do token JWT no navegador.
  - `authService.ts`, `doadoresService.ts`, `bolsasService.ts`, `estoqueService.ts`, `healthService.ts`.
- `src/hooks/`: hooks de estado e carregamento (`useAuth.ts`, `useBolsas.ts`, `useBolsaDetalhe.ts`, `useEstoque.ts`, `useHealthCheck.ts`).
- `src/components/`: componentes reutilizáveis, incluindo `AppHeader.tsx`, `HealthStatusFeedback.tsx`, fluxo de bolsas (`components/bolsas/`, com QR Code via `qrcode.react`) e fluxo de estoque (`components/estoque/`).
- `src/pages/`: telas principais do protótipo:
  - `LoginPage.tsx`: autenticação multiperfil (`OPERADOR` e `GESTOR`, US28).
  - `BolsasPage.tsx`: coleta de bolsas, geração de QR Code, triagem sorológica e linha do tempo auditável (US09–US13).
  - `EstoquePage.tsx`: painel de estoque por tipo sanguíneo, resumo KPI e alertas de nível crítico (US15).
  - `StatusPage.tsx`: diagnóstico de conectividade com a API e banco (`GET /health`) com aviso de _cold start_.
- `src/utils/formatters.ts`: formatação de datas, rótulos de status, eventos e níveis de estoque.
- `src/App.tsx`: roteamento por estado de autenticação e perfil (RBAC).

## Execução Local

```powershell
cd frontend
npm install
Copy-Item .env.example .env
# Ajuste VITE_API_URL no .env se a API não estiver em http://localhost:8000
npm run dev
```

Build de produção e verificação de qualidade (Etapa 3):

```powershell
npm run lint
npm run format:check
npm run build
```

> As regras de complexidade (`<= 10`), tamanho de função (`<= 40` linhas) e parâmetros (`<= 4`) estão configuradas em [eslint.config.js](./eslint.config.js) e [.prettierrc](./.prettierrc), seguindo [../AGENTS.md](../AGENTS.md).

## Deploy na Vercel

1. No painel da Vercel: **Add New... → Project** → importe `GeovaneVentura/sangueconecta`.
2. Configurações do projeto:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Variável de ambiente (**Environment Variables**):
   - `VITE_API_URL`: URL pública do backend no Render (ex.: `https://sangueconecta-api.onrender.com`, **sem barra no final**)
4. Após o deploy na Vercel, copie a URL gerada e adicione-a em `CORS_ORIGINS` no painel do Render.
