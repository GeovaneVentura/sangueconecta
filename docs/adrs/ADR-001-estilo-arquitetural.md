# ADR-001 — Estilo Arquitetural do MVP

- **Status:** Aceito (mantido da etapa de Projeto Arquitetural)
- **Data:** Projeto Arquitetural (referenciado na Etapa 1 em 28/11/2026)

## Contexto

Equipe de 2 a 3 integrantes, prazo de um semestre acadêmico, pouca experiência prévia com sistemas distribuídos e um requisito crítico de consistência no estado da bolsa de sangue (rastreabilidade auditável entre coleta, triagem sorológica, descarte automático e estoque).

## Decisão

Adotar um **Monólito Modular** com **banco de dados relacional único** (Proposta A), com módulos de fronteira clara por épico/domínio (`Autenticação & Perfis`, `Doadores`, `Rastreabilidade de Bolsas`, `Estoque` e módulos futuros), preparando uma eventual extração futura de serviços sem pagar o custo operacional agora.

Internamente, cada módulo segue estritamente a separação em camadas:

1. **Router / Controller:** recebimento HTTP, validação de entrada/saída e aplicação de permissões; **nenhuma regra de negócio**.
2. **Service:** orquestração das regras de negócio e controle de transações ACID; **nenhum acesso direto a SQL**.
3. **Repository (Camada de Repositórios):** acesso exclusivo ao banco de dados PostgreSQL.

## Alternativas Consideradas

- **Proposta B — Arquitetura orientada a serviços com mensageria assíncrona:** descartada nesta fase pelo maior custo operacional (múltiplos deploys, barramento de eventos, observabilidade) e pela consistência eventual entre estoque e movimentações, incompatíveis com o prazo e com a simplicidade exigida para o protótipo.

## Consequências

- **Ganhos:** desenvolvimento mais rápido, consistência forte garantida por transações ACID (ex.: atualizar o status da bolsa para `DESCARTADA`, bloquear e registrar o evento de auditoria atomicamente), menor custo de infraestrutura (um único serviço backend no Render e um único banco no Neon) e depuração simplificada.
- **Custos aceitos:** escalabilidade horizontal limitada (o backend escala como um bloco único) e menor isolamento de falhas entre módulos no mesmo processo.
