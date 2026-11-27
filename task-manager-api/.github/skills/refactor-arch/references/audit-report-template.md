# Architecture Audit Report Template

## Purpose and output rules

Use this reference during **Phase 2 only**. Produce a concise, evidence-based audit report in **Brazilian Portuguese (pt-BR)**. Preserve technical identifiers, paths, HTTP methods, and code symbols in their original form. Do not modify application code or execute Phase 3 while writing this report.

The report must be usable as the explicit, bounded implementation contract for Phase 3. Do not fabricate findings, file lines, endpoint behavior, commands, or test results to fill the template. Mark unknown facts as `NÃO VERIFICADO` and explain the limitation. Use exact paths relative to the target project root, with current line numbers confirmed in source. Never quote secrets or payment data.

## Output location

- `code-smells-project` -> parent repository `reports/audit-project-1.md`
- `ecommerce-api-legacy` -> parent repository `reports/audit-project-2.md`
- `task-manager-api` -> parent repository `reports/audit-project-3.md`
- Other project -> `reports/audit-<project-name>.md` at its repository root

Resolve the root from the filesystem; never assume a hardcoded absolute path. Creating the report is the only permitted filesystem write in Phase 2.

## Report skeleton

Copy the structure below and replace bracketed placeholders with verified information. Remove instructional placeholders before saving. Include all sections even if some say `NÃO VERIFICADO` or `Não aplicável`.

---

# Relatório de Auditoria Arquitetural — [nome do projeto]

## 1. Identificação e escopo

| Campo                     | Resultado                                    |
| ------------------------- | -------------------------------------------- |
| Projeto                   | [nome]                                       |
| Stack                     | [linguagem, framework e versões confirmadas] |
| Banco/ORM                 | [identificado ou não verificado]             |
| Domínio                   | [descrição objetiva]                         |
| Arquitetura atual         | [descrição e evidências]                     |
| Arquivos-fonte analisados | [quantidade e regra de contagem]             |
| Arquivos/áreas excluídos  | [dependências, gerados etc.]                 |
| Data da auditoria         | [data observada, não inventar]               |

**Limites da análise:** [arquivos não lidos, dependências não auditadas, ausência de testes etc.]

## 2. Resumo executivo

| Severidade | Quantidade |
| ---------- | ---------: |
| CRITICAL   |        [n] |
| HIGH       |        [n] |
| MEDIUM     |        [n] |
| LOW        |        [n] |
| **TOTAL**  | **[soma]** |

**Critérios acadêmicos:** [ATENDIDO/NÃO ATENDIDO] mínimo de 5 findings distintos; [ATENDIDO/NÃO ATENDIDO] ao menos 1 CRITICAL ou HIGH; [ATENDIDO/NÃO ATENDIDO] ao menos 2 MEDIUM; [ATENDIDO/NÃO ATENDIDO] ao menos 2 LOW. Se a evidência não sustentar algum mínimo, registrar a lacuna sem inventar achados.

**Riscos principais:** [síntese curta].

## 3. Findings (ordenados por severidade e impacto)

### [ID] [CRITICAL|HIGH|MEDIUM|LOW] — [título objetivo]

- **Localização:** `[caminho/arquivo.ext:linha-inicial-linha-final]` [ou múltiplas referências exatas, se necessário].
- **Evidência observada:** [comportamento ou trecho curto redigido sem dados sensíveis; distinguir leitura estática de teste executado].
- **Causa e impacto:** [por que é problema; cenário de falha plausível e impacto contextual].
- **Recomendação:** [ação concreta, camada de destino e condição de segurança].
- **Confiança:** [ALTA|MÉDIA|BAIXA]; **verificação pendente:** [teste necessário ou `Nenhuma`].
- **Status pré-refatoração:** `ABERTO`.

[Repetir apenas para findings distintos. Consolidar manifestações da mesma causa quando apropriado. IDs estáveis, por exemplo `P1-001`, `P2-001`, `P3-001`.]

## 4. APIs deprecated e dependências

- **Uso direto de API deprecated/legada:** [API, caminho:linha, versão relevante, alternativa suportada; ou `Não identificado com evidência suficiente`].
- **Dependências obsoletas/transitivas:** [evidência específica, distinguindo de chamadas diretas; ou `Não verificado`].
- **Limitações:** [versões não confirmadas, ausência de auditoria de vulnerabilidades etc.].

Não classificar uma API como deprecated somente por parecer antiga. Não confundir dependência transitiva marcada como deprecated com uso direto pelo projeto.

## 5. Inventário de contratos HTTP e baseline

| Método          | Rota    | Autenticação atual/esperada   | Contrato conhecido                           | Validação planejada                            |
| --------------- | ------- | ----------------------------- | -------------------------------------------- | ---------------------------------------------- |
| [GET/POST/etc.] | [/rota] | [descrição ou NÃO VERIFICADO] | [status/campos observados ou NÃO VERIFICADO] | [smoke test e caso negativo, quando aplicável] |

**Comandos existentes de inicialização/teste:** [somente comandos identificados em manifests, README ou código].

**Baseline executado nesta fase?** `NÃO` por padrão: a Fase 2 é de inspeção; caso haja evidência de execução já disponível, descrevê-la sem inventar resultados. A Fase 3 deve capturar baseline seguro antes de editar.

## 6. Arquitetura MVC alvo

| Camada             | Responsabilidade                           | Módulos existentes a preservar | Alterações propostas |
| ------------------ | ------------------------------------------ | ------------------------------ | -------------------- |
| Routes/Views       | HTTP, binding e serialização               | [...]                          | [...]                |
| Controllers        | Orquestração do caso de uso                | [...]                          | [...]                |
| Services           | Regras de negócio                          | [...]                          | [...]                |
| Repositories       | Persistência, consultas e transações       | [...]                          | [...]                |
| Models             | Entidades/estrutura de domínio             | [...]                          | [...]                |
| Config             | Ambiente e segredos                        | [...]                          | [...]                |
| Errors/Middlewares | Tratamento de erros e proteção transversal | [...]                          | [...]                |

**Fluxo de dependências esperado:** `Routes -> Controllers -> Services -> Repositories -> Models/DB` (adaptar ao framework sem criar camadas vazias). Indicar entry point e como a composição/injeção ocorrerá. Reutilizar estruturas corretas existentes.

## 7. Plano de refatoração priorizado — sujeito à aprovação

Definir um escopo pequeno, implementável e verificável. Priorizar segurança CRITICAL/HIGH e separação MVC; buscar aproximadamente cinco correções de alto valor quando viável, sem transformar a contagem em obrigação artificial. **O relatório pode conter mais findings do que o plano de correção.**

| Ordem | Findings atendidos | Alteração concreta | Arquivos/camadas previstos | Critério de aceite verificável | Risco/compatibilidade |
| ----- | ------------------ | ------------------ | -------------------------- | ------------------------------ | --------------------- |
| 1     | [IDs]              | [mudança]          | [destinos]                 | [teste/checagem objetiva]      | [risco]               |
| 2     | [IDs]              | [mudança]          | [destinos]                 | [teste/checagem objetiva]      | [risco]               |

**Fora do escopo nesta execução:** [IDs e justificativas].

**Preservar:** [rotas, métodos, formato de respostas, dados e comportamentos legítimos].

**Mudanças intencionais de contrato por segurança:** [por exemplo, 401/403 em acesso indevido; listar endpoints afetados; se nenhuma, escrever `Nenhuma prevista`].

**Dependências/migrações:** [necessidade, custo e risco; evitar mudanças amplas].

**Authentication and legacy-data compatibility (when applicable):** Before requesting Phase 3 approval, define how authorized test users and roles will be provisioned without hardcoded production credentials; how existing credentials and legacy records will remain usable or be migrated/reset safely; and which legitimate authenticated workflows must continue to function. Specify positive and negative acceptance tests, including successful authorized operations, rejected anonymous/forbidden access, and valid/invalid login where relevant. If a safe strategy cannot be established from available evidence, mark it as an unresolved decision and exclude the affected change from the approved implementation scope until clarified. Do not assume that returning 401/403 alone proves successful refactoring.

**Ordem incremental:** [config/segurança -> persistência -> services -> controllers -> routes -> erros -> validação; ajustar à necessidade].

**Condições para interromper/escalar:** [incompatibilidade inesperada, dados legados, migração destrutiva, ausência de credenciais de teste, contrato não aprovado].

## 8. Plano de validação da Fase 3

| Verificação           | Comando ou procedimento previsto                      | Critério de sucesso                                                     |
| --------------------- | ----------------------------------------------------- | ----------------------------------------------------------------------- |
| Sintaxe/imports/build | [comando específico ou NÃO VERIFICADO]                | [sem erro]                                                              |
| Boot                  | [comando e ambiente isolado]                          | [processo inicializa]                                                   |
| Endpoints existentes  | [lista/testes com dados descartáveis]                 | [respostas compatíveis ou mudança de segurança aprovada]                |
| Segurança             | [acesso anônimo, autenticação, autorização, segredos] | [negação e proteção corretas]                                           |
| Persistência          | [transações, rollback, integridade, se aplicável]     | [sem dados inconsistentes]                                              |
| MVC real              | [inspeção de imports/chamadas]                        | [routes sem regras pesadas, controllers sem SQL, repositories sem HTTP] |

Não declarar sucesso com base apenas em compilação, boot ou existência de diretórios. Se não houver testes automáticos, planejar smoke tests mínimos e registrar cobertura limitada.

## 9. Aprovação humana obrigatória

**Status:** `AGUARDANDO_APROVACAO`

**Escopo solicitado:** somente as alterações da seção 7, com validação da seção 8. Nenhuma mudança de código, instalação de dependências, migração ou operação destrutiva foi autorizada nesta fase.

**Pergunta ao usuário:** `Phase 2 concluída. Aprova executar a Fase 3 conforme o plano apresentado? (sim/não)`

---

## Consistency checks before saving

1. All finding IDs are unique; severity order is CRITICAL -> HIGH -> MEDIUM -> LOW.
2. Each finding has observed evidence and verified exact path/line; no secrets appear.
3. Counts equal the number of actual finding sections; no duplicate root causes inflated the total.
4. Findings and proposed fixes are distinct: deferred items remain documented.
5. Every proposed change has an acceptance criterion and identifies affected layers.
6. The endpoint inventory distinguishes observed contracts from unknowns.
7. Deprecated API checks distinguish direct usage from dependency status.
8. The report is saved to the correct repository-level path.
9. Phase 3 remains blocked until an explicit affirmative response to the approval question.
10. When authentication, authorization, or legacy credential handling changes, the plan explicitly covers authorized test-user provisioning, legacy-data compatibility, positive and negative security tests, and any unresolved decisions before Phase 3 approval.

## Token-efficiency guidance

- Reuse Phase 1 stack and route inventory instead of scanning the entire project again.
- Cite short evidence spans; do not paste whole source files or repeated logs.
- Keep the proposed plan focused on high-impact fixes and a testable MVC boundary.
- Do not perform speculative dependency research or broad upgrades without evidence.
