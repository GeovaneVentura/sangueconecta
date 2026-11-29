# SangueConecta — Frontend

Aplicação web SPA do sistema **SangueConecta**, construída com **React + Vite + TypeScript**.

## Arquitetura Interna

- `src/services/apiClient.ts`: cliente HTTP centralizado que lê exclusivamente `VITE_API_URL`.
- `src/services/healthService.ts`: serviço de verificação de saúde (`GET /health`) com medição de latência.
- `src/components/HealthStatusFeedback.tsx`: renderização dos estados de carregamento (_cold start_), sucesso (`API OK · Banco OK`) e erro.
- `src/App.tsx`: tela principal do esqueleto ambulante orquestrando a verificação.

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
