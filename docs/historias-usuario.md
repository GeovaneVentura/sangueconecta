# Histórias de Usuário e Critérios de Aceite — SangueConecta

Este documento consolida o recorte priorizado para o protótipo implantado (Seção 1), o mapeamento com os wireframes já produzidos (Seção 2) e o backlog completo dos 8 épicos levantados na Engenharia de Requisitos (Seção 3).

---

## 1. Escopo do Protótipo (Histórias Priorizadas — Opção A)

O protótipo implementa o **núcleo de rastreabilidade da bolsa de sangue e monitoramento de estoque**, composto por histórias *Must have* selecionadas para demonstrar consistência transacional ACID, auditoria imutável e segregação de perfis de acesso.

### US28 — Autenticação e Controle de Acesso por Perfil (RBAC)

> **Como** usuário do hemocentro (Operador ou Gestor), **quero** autenticar-me com minhas credenciais e acessar apenas as funcionalidades permitidas ao meu perfil, **para que** garantir a segurança dos dados de triagem sorológica e a integridade das operações.

**Perfis ativos no protótipo:**
- `OPERADOR`: registra coleta de bolsas e resultados de triagem sorológica; consulta bolsas e linha do tempo.
- `GESTOR`: visualiza o painel de estoque por tipo sanguíneo; consulta bolsas e linha do tempo. *(Não pode registrar coleta ou triagem.)*

**Critérios de Aceite (Dado / Quando / Então):**
1. **Login válido:** *Dado* que informo e-mail e senha válidos de um usuário ativo, *quando* envio para `POST /api/v1/auth/login`, *então* recebo um token JWT (`access_token`) válido contendo identificador, perfil (`OPERADOR` ou `GESTOR`) e hemocentro vinculado, além dos dados básicos do usuário.
2. **Credenciais inválidas:** *Dado* que informo e-mail inexistente ou senha incorreta, *quando* submeto o login, *então* recebo erro `401 Unauthorized` sem revelar qual campo falhou.
3. **Acesso sem token:** *Dado* que chamo qualquer rota protegida sem cabeçalho `Authorization: Bearer <token>` válido, *quando* a API processa a requisição, *então* retorna `401 Unauthorized`.
4. **Segregação por perfil:** *Dado* que estou autenticado como `GESTOR`, *quando* tento registrar uma coleta (`POST /api/v1/bolsas`) ou triagem (`POST /api/v1/bolsas/{id}/triagem`), *então* recebo `403 Forbidden`. Da mesma forma, um usuário `OPERADOR` ao tentar acessar `GET /api/v1/estoque` recebe `403 Forbidden`.

---

### US09 + US10 — Registro de Coleta de Bolsa e Código Único com QR Code

> **Como** operador do hemocentro, **quero** registrar uma nova bolsa de sangue coletada vinculada a um doador e gerar automaticamente seu código único com QR Code, **para que** iniciar a rastreabilidade física e digital da bolsa.

**Regras de Negócio:**
- O doador deve existir previamente na base (doadores fictícios cadastrados via *seed*) e o `tipo_sanguineo` da bolsa é herdado automaticamente do doador selecionado.
- O volume coletado deve estar entre **350 ml e 500 ml** (limites técnicos de bolsa padrão de sangue total).
- O código único segue o formato legível e determinístico `SC-YYYYMMDD-XXXXXX` (onde `XXXXXX` é uma sequência alfanumérica única em maiúsculas).
- Na criação, a bolsa recebe obrigatoriamente status inicial `"COLETADA"`, `bloqueada = false`, e registra o primeiro evento na linha do tempo (`"COLETA_REGISTRADA"`).
- O código único é convertido em QR Code visual diretamente no frontend (renderização em tela/SVG/Canvas, dispensando hardware de impressão).

**Critérios de Aceite (Dado / Quando / Então):**
1. **Registro válido:** *Dado* que estou autenticado como `OPERADOR` e seleciono um doador existente, informando data/hora da coleta (não futura), volume entre 350 e 500 ml e nome do responsável pela coleta, *quando* submeto `POST /api/v1/bolsas`, *então* a bolsa é persistida com status `"COLETADA"`, código único gerado no formato `SC-YYYYMMDD-XXXXXX` e evento `"COLETA_REGISTRADA"` gravado na mesma transação.
2. **QR Code em tela:** *Dado* que a bolsa foi criada ou consultada em detalhes, *quando* a tela exibe os dados da bolsa, *então* o código único e seu QR Code correspondente são renderizados na interface.
3. **Validação de entrada:** *Dado* que informo volume fora de `[350, 500]`, data/hora futura ou doador inexistente, *quando* submeto o formulário, *então* a API rejeita o pedido (`422` ou `404`) sem criar bolsa nem evento.

---

### US11 + US13 — Triagem Sorológica e Descarte Automático com Bloqueio

> **Como** operador do hemocentro (e como sistema garantindo segurança transfusional), **quero** registrar o resultado da triagem sorológica da bolsa e descartar/bloquear automaticamente qualquer bolsa reagente, **para que** determinar a aptidão da bolsa e impedir o uso indevido de sangue não apto.

**Marcadores sorológicos obrigatórios:**
1. `hiv`
2. `hepatite_b`
3. `hepatite_c`
4. `sifilis`
5. `chagas`

Cada marcador aceita exclusivamente os valores `"NEGATIVO"` ou `"POSITIVO"`.

**Regras de Negócio (executadas em transação ACID única):**
- Apenas bolsas com status `"COLETADA"` e `bloqueada = false` podem receber triagem sorológica.
- Se **todos os 5 marcadores** forem `"NEGATIVO"`:
  - Status da bolsa muda para `"APTA"` (`bloqueada` permanece `false`).
  - Um evento `"TRIAGEM_APROVADA"` é adicionado à linha do tempo.
- Se **qualquer um dos 5 marcadores** for `"POSITIVO"`:
  - Status da bolsa muda automaticamente para `"DESCARTADA"`.
  - A flag `bloqueada` passa para `true`.
  - Um evento de auditoria `"DESCARTE_AUTOMATICO"` é adicionado à linha do tempo listando explicitamente os marcadores que testaram `"POSITIVO"`.
- Uma bolsa com status `"DESCARTADA"` (`bloqueada = true`) ou já `"APTA"` não pode sofrer nova triagem nem qualquer movimentação de estoque (`409 Conflict`).

**Critérios de Aceite (Dado / Quando / Então):**
1. **Triagem aprovada:** *Dado* uma bolsa com status `"COLETADA"`, *quando* o `OPERADOR` envia os 5 marcadores como `"NEGATIVO"` para `POST /api/v1/bolsas/{id}/triagem`, *então* a bolsa muda para `"APTA"`, `bloqueada` segue `false` e o evento `"TRIAGEM_APROVADA"` é registrado na linha do tempo.
2. **Triagem reprovada e descarte automático:** *Dado* uma bolsa com status `"COLETADA"`, *quando* o `OPERADOR` envia ao menos um marcador como `"POSITIVO"`, *então* na mesma transação a bolsa passa para `"DESCARTADA"`, `bloqueada` torna-se `true`, um registro de triagem é salvo e o evento de auditoria `"DESCARTE_AUTOMATICO"` é gravado identificando os marcadores positivos.
3. **Bloqueio de bolsa descartada ou já triada:** *Dado* uma bolsa já `"DESCARTADA"` ou `"APTA"`, *quando* qualquer tentativa de nova triagem é enviada, *então* a API retorna `409 Conflict` e não altera o estado nem o histórico da bolsa.

---

### US12 — Linha do Tempo Completa e Imutável da Bolsa

> **Como** operador ou gestor do hemocentro, **quero** visualizar a linha do tempo completa de eventos de uma bolsa de sangue, **para que** garantir rastreabilidade auditável e sem furos do início ao fim.

**Regras de Negócio:**
- A tabela de eventos segue modelo *append-only*: não existem endpoints para editar ou excluir eventos.
- Os eventos são exibidos sempre em ordem cronológica crescente (`ocorrido_em ASC`, `id ASC`).
- Cada evento registra: tipo (`COLETA_REGISTRADA`, `TRIAGEM_APROVADA`, `DESCARTE_AUTOMATICO`), data/hora, ator/responsável que executou a ação e metadados/detalhes relevantes.

**Critérios de Aceite (Dado / Quando / Então):**
1. **Ordem cronológica e completude:** *Dado* uma bolsa com coleta registrada e triagem realizada, *quando* consulto `GET /api/v1/bolsas/{id}/timeline`, *então* recebo todos os eventos ordenados do mais antigo ao mais recente, contendo tipo, data/hora, responsável e descrição/detalhes.
2. **Bolsa inexistente:** *Dado* um identificador de bolsa que não existe, *quando* consulto a linha do tempo, *então* recebo `404 Not Found`.

---

### US15 — Painel de Estoque Atual por Tipo Sanguíneo

> **Como** gestor do hemocentro, **quero** visualizar o estoque atual segregado por tipo sanguíneo com indicação de nível, **para que** monitorar níveis críticos e agir preventivamente.

**Regras de Negócio:**
- Apenas bolsas com status `"APTA"` e `bloqueada = false` contabilizam como estoque disponível. Bolsas `"COLETADA"` (aguardando triagem) e `"DESCARTADA"` **não** entram na contagem disponível.
- O painel deve retornar sempre todos os **8 tipos sanguíneos** (`A+`, `A-`, `B+`, `B-`, `AB+`, `AB-`, `O+`, `O-`), mesmo quando a quantidade disponível for `0`.
- A classificação do nível utiliza os limiares configurados por tipo sanguíneo na tabela de parâmetros do hemocentro (populados via *seed*):
  - `quantidade <= nivel_critico` → `"CRITICO"`
  - `nivel_critico < quantidade <= nivel_baixo` → `"BAIXO"`
  - `quantidade > nivel_baixo` → `"NORMAL"`

**Critérios de Aceite (Dado / Quando / Então):**
1. **Cálculo correto de estoque apto:** *Dado* que existem no hemocentro bolsas `APTA`, `COLETADA` e `DESCARTADA` para `O-`, *quando* o `GESTOR` acessa `GET /api/v1/estoque`, *então* a contagem de `O-` reflete exclusivamente as bolsas `APTA` não bloqueadas e exibe o indicador correspondente (`CRITICO`, `BAIXO` ou `NORMAL`).
2. **Presença dos 8 tipos:** *Dado* um tipo sanguíneo sem nenhuma bolsa apta cadastrada, *quando* consulto `GET /api/v1/estoque`, *então* esse tipo aparece na resposta com `quantidade: 0` e nível `"CRITICO"`.
3. **Atualização imediata pós-triagem:** *Dado* que uma bolsa `COLETADA` é aprovada como `APTA` na US11, *quando* o painel de estoque é recarregado, *então* a quantidade do tipo sanguíneo correspondente incrementa em `+1`.

---

## 2. Mapeamento com os Wireframes Existentes

O protótipo aproveita diretamente 3 dos 5 wireframes produzidos na etapa de Engenharia de Requisitos:

| Wireframe Original | Tela no Protótipo | Histórias Cobertas |
|---|---|---|
| **Tela 01 — Autenticação multiperfil** | Login com e-mail e senha (perfis `OPERADOR` e `GESTOR`) | US28 |
| **Tela 04 — Registro e rastreamento da bolsa** | Cadastro de nova coleta, exibição de código/QR Code, formulário de triagem sorológica e histórico de eventos imutável | US09, US10, US11, US12, US13 |
| **Tela 05 — Painel de estoque, solicitações e transferências** | Bloco superior de **Estoque atual por tipo sanguíneo** (cards com nível `Crítico`, `Baixo`, `Normal`) | US15 |

*(Nota editorial: os wireframes Telas 02 e 03 referem-se ao fluxo do Doador — E1 e E2 — e os blocos inferiores da Tela 05 referem-se a Solicitações e Transferências — E5 — ficando para incrementos posteriores ao protótipo.)*

---

## 3. Visão Geral do Backlog Completo (28 Histórias / 8 Épicos)

Para rastreabilidade integral com a entrega de Engenharia de Requisitos *(corrigindo a referência interna da introdução original para Seção 5 = Protótipo de Telas e Seção 6 = Cronograma)*, a tabela abaixo registra todas as histórias originais e seu status neste protótipo:

| Épico | ID | Resumo da História | Prior. Original | No Protótipo? |
|---|---|---|---|---|
| **E1 — Cadastro e Gestão de Doadores** | US01 | Cadastro do doador com tipo sanguíneo | Must | Não (doadores via *seed*) |
| E1 | US02 | Histórico de doações do doador | Must | Não |
| E1 | US03 | Próxima data apta para doar | Should | Não |
| E1 | US04 | Checklist de triagem preliminar | Should | Não |
| **E2 — Agendamento de Doações** | US05 | Listar hemocentros próximos | Must | Não |
| E2 | US06 | Agendar doação com comprovante | Must | Não |
| E2 | US07 | Cancelar ou reagendar doação | Must | Não |
| E2 | US08 | Agenda diária do operador | Must | Não |
| **E3 — Registro e Rastreabilidade da Bolsa** | **US09** | **Registrar nova bolsa coletada vinculada ao doador** | **Must** | **Sim** |
| E3 | **US10** | **Gerar código único com QR Code para a bolsa** | **Must** | **Sim** |
| E3 | **US11** | **Registrar resultado da triagem sorológica (`Apta`/`Descartada`)** | **Must** | **Sim** |
| E3 | **US12** | **Visualizar linha do tempo completa da bolsa** | **Must** | **Sim** |
| E3 | **US13** | **Descartar e bloquear automaticamente bolsas reprovadas** | **Must** | **Sim** |
| E3 | US14 | Registrar uso/transfusão em hospital | Should | Não |
| **E4 — Gestão de Estoque** | **US15** | **Visualizar estoque atual por tipo sanguíneo (crítico/baixo/normal)** | **Must** | **Sim** |
| E4 | US16 | Alerta automático de estoque abaixo do mínimo (até 5 min) | Should | Não |
| E4 | US17 | Configurar níveis mínimos de estoque por tipo | Could | Não |
| **E5 — Solicitação e Transferências** | US18 | Hospital enviar pedido de bolsas | Must | Não |
| E5 | US19 | Gestor priorizar solicitações por urgência | Must | Não |
| E5 | US20 | Solicitar transferência de bolsas entre hemocentros | Must | Não |
| E5 | US21 | Atualizar status de transferência | Should | Não |
| **E6 — Notificações e Alertas** | US22 | Notificar doador quando apto a doar | Should | Não |
| E6 | US23 | Lembrete 24h antes do agendamento | Could | Não |
| E6 | US24 | Notificação imediata de solicitações urgentes (até 1 min) | Must | Não |
| **E7 — Relatórios e Dashboards** | US25 | Dashboard de indicadores operacionais | Should | Não |
| E7 | US26 | Relatórios exportáveis em PDF/CSV | Could | Não |
| **E8 — Administração do Sistema** | US27 | Cadastrar e gerenciar hemocentros e hospitais | Must | Não |
| E8 | **US28** | **Gerenciar permissões de acesso por perfil de usuário** | **Must** | **Sim (perfis Operador e Gestor)** |
