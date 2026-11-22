# Relatório de Auditoria Arquitetural — ecommerce-api-legacy

## 1. Identificação e escopo

| Campo | Resultado |
| --- | --- |
| Projeto | `ecommerce-api-legacy` |
| Stack | JavaScript/Node.js; Express declarado como `^4.18.2` |
| Banco/ORM | SQLite em memória via `sqlite3 ^5.1.6`; sem ORM |
| Domínio | LMS/e-commerce com cursos, usuários, matrículas e pagamentos |
| Arquitetura atual | Monólito: `AppManager` registra rotas, executa SQL, aplica regras de checkout, agrega relatórios e monta respostas HTTP |
| Arquivos-fonte analisados | 3 arquivos `.js` em `src/` (`app.js`, `AppManager.js`, `utils.js`); `package.json`, `README.md` e `api.http` usados como suporte |
| Arquivos/áreas excluídos | Dependências, lockfile interno, cache, `.git` e projetos irmãos |
| Data da auditoria | 2026-11-22 |

**Limites da análise:** análise estática nesta fase; a aplicação não foi iniciada e nenhum endpoint foi exercitado. Os testes automatizados não foram encontrados. Não foi verificada a versão instalada em runtime nem a execução real de autenticação ou autorização.

## 2. Resumo executivo

| Severidade | Quantidade |
| --- | ---: |
| CRITICAL | 0 |
| HIGH | 4 |
| MEDIUM | 4 |
| LOW | 2 |
| **TOTAL** | **10** |

**Critérios acadêmicos:** **ATENDIDO**, mínimo de 5 findings distintos; **ATENDIDO**, ao menos 1 CRITICAL/HIGH; **ATENDIDO**, ao menos 2 MEDIUM; **ATENDIDO**, ao menos 2 LOW.

**Riscos principais:** credenciais e dados sensíveis hardcoded ou expostos em logs, proteção de senha inadequada, operações administrativas públicas, integridade parcial em checkout/deleção e acoplamento extremo entre HTTP, negócio e persistência.

## 3. Findings (ordenados por severidade e impacto)

### P2-001 HIGH — Credenciais e segredo de gateway configurados no código

- **Localização:** `src/utils.js:1-7`, `src/utils.js:25`.
- **Evidência observada:** configuração contém usuário, senha, chave de pagamento e parâmetros SMTP em constantes do módulo. O gateway key é lido por `AppManager`.
- **Causa e impacto:** qualquer cópia do código ou artefato distribuído pode expor credenciais. A chave pode ser usada indevidamente caso corresponda a um ambiente real.
- **Recomendação:** mover valores para ambiente ou secret store, remover defaults de produção, falhar com segurança quando secret obrigatório estiver ausente e remover o segredo dos logs.
- **Confiança:** ALTA para hardcoding; **verificação pendente:** confirmação de quais valores são reais e quais são ilustrativos.
- **Status pré-refatoração:** `ABERTO`.

### P2-002 HIGH — Rotas administrativas e de deleção sem autenticação/guarda demonstrada

- **Localização:** `src/AppManager.js:80-129`, `src/AppManager.js:131-135`.
- **Evidência observada:** o relatório financeiro e a deleção de usuário são registrados diretamente sem middleware, autenticação ou verificação de papel/propriedade.
- **Causa e impacto:** clientes que alcancem a API podem consultar dados financeiros e usuários ou remover registros.
- **Recomendação:** introduzir middleware de autenticação e autorização por papel/entidade; usar 401 para identidade ausente e 403 para acesso insuficiente.
- **Confiança:** ALTA; **verificação pendente:** decisão sobre modelo de identidade, papéis e provisionamento seguro de usuários de teste.
- **Status pré-refatoração:** `ABERTO`.

### P2-003 HIGH — Senhas armazenadas com função reversível inadequada

- **Localização:** `src/utils.js:17-23`, `src/AppManager.js:68-70`.
- **Evidência observada:** `badCrypto` usa repetidas transformações Base64 e limita o resultado a dez caracteres. O resultado é persistido na coluna de senha ao criar usuário.
- **Causa e impacto:** a proteção não oferece hash adaptativo ou salt próprio de senha e facilita recuperação/cracking. Credenciais existentes ficam com formato legado não verificado.
- **Recomendação:** usar bcrypt/Argon2/PBKDF2 com salt via padrão suportado pelo runtime, nunca Base64 como proteção e planejar migração/compatibilidade dos usuários existentes.
- **Confiança:** ALTA; **verificação pendente:** testes de registro, persistência sem segredo serializado e verificação de credenciais legadas.
- **Status pré-refatoração:** `ABERTO`.

### P2-004 HIGH — God class mistura HTTP, SQL, domínio, pagamento e relatório

- **Localização:** `src/AppManager.js:8-135`, `src/app.js:5-13`.
- **Evidência observada:** `AppManager` cria o banco, carrega schema/seeds, registra três rotas, executa consultas, calcula status de pagamento, cria usuários/matrículas/pagamentos e monta respostas. `app.js` apenas delega todo o boot à classe.
- **Causa e impacto:** fronteiras de teste e responsabilidade estão colapsadas; mudanças em uma rota ou segurança podem quebrar SQL e regras não relacionadas.
- **Recomendação:** separar entry point, rotas, controllers, services, repositories, models, configuração e erros. Reutilizar Express e sqlite3; não criar camadas vazias.
- **Confiança:** ALTA; **verificação pendente:** nenhuma para a evidência estática; teste de imports e endpoints após refatoração.
- **Status pré-refatoração:** `ABERTO`.

### P2-005 MEDIUM — Checkout não é uma unidade transacional

- **Localização:** `src/AppManager.js:50-60`, `src/AppManager.js:69-72`.
- **Evidência observada:** criação de usuário, matrícula e pagamento ocorre em callbacks separados; não há `BEGIN`, rollback ou compensação explícita entre as escrituras.
- **Causa e impacto:** uma falha após matrícula ou antes do pagamento pode deixar registros parciais. O risco foi identificado estaticamente, não reproduzido.
- **Recomendação:** encapsular as escritas relacionadas em uma transação de banco ou compensação explícita por caso de uso, com rollback em erro.
- **Confiança:** ALTA para ausência de transação; **verificação pendente:** teste de falha entre escrita de matrícula e pagamento em banco descartável.
- **Status pré-refatoração:** `ABERTO`.

### P2-006 MEDIUM — Relatório financeiro executa consultas repetidas em loops

- **Localização:** `src/AppManager.js:83-121`.
- **Evidência observada:** após listar cursos, o código consulta matrículas por curso e depois usuário e pagamento por matrícula dentro de estruturas encadeadas.
- **Causa e impacto:** o número de consultas cresce com cursos e matrículas, elevando latência e complexidade; concorrência é aninhada por callbacks.
- **Recomendação:** usar consulta agregada/join ou agrupamento em lote no repository, mantendo a leitura do relatório em uma única operação quando viável.
- **Confiança:** ALTA; **verificação pendente:** medição não realizada nesta fase.
- **Status pré-refatoração:** `ABERTO`.

### P2-007 MEDIUM — Validação de entrada incompleta e pagamento frágeis

- **Localização:** `src/AppManager.js:28-35`, `src/AppManager.js:43-48`.
- **Evidência observada:** apenas presença de cinco campos é verificada. Não há validação de tipos, formato de e-mail, tamanho, limite de `c_id` ou formato seguro do dado de cartão. O status é decidido localmente por prefixo do número.
- **Causa e impacto:** entradas inválidas podem produzir falhas inesperadas ou estados incorretos; dados sensíveis são tratados como texto simples no handler.
- **Recomendação:** criar schema de requisição, validar tipos/formatos e limites na rota/controller e impedir armazenamento/log de dados de cartão.
- **Confiança:** ALTA; **verificação pendente:** baseline do contrato real e testes negativos.
- **Status pré-refatoração:** `ABERTO`.

### P2-008 MEDIUM — Erros de banco e HTTP são tratados apenas por callbacks locais

- **Localização:** `src/AppManager.js:37-41`, `src/AppManager.js:50-60`, `src/AppManager.js:83-129`.
- **Evidência observada:** há respostas diferentes diretamente em callbacks, mas nenhum middleware central; o relatório ignora alguns erros de consultas encadeadas e pode montar respostas incompletas.
- **Causa e impacto:** falhas podem permanecer ocultas ou produzir respostas inconsistentes; é difícil aplicar formato/status/log seguro em todos os casos.
- **Recomendação:** propagar erros tipados até um middleware central, registrar sem dados sensíveis e padronizar status/resposta.
- **Confiança:** ALTA; **verificação pendente:** teste de erro injetado em banco descartável.
- **Status pré-refatoração:** `ABERTO`.

### P2-009 LOW — Estado global mutável em cache

- **Localização:** `src/utils.js:9-15`.
- **Evidência observada:** `globalCache` é um objeto compartilhado pelo processo e alterado por `logAndCache`.
- **Causa e impacto:** estado pode vazar entre requisições em ambiente concorrente ou inflar no processo; não há TTL nem armazenamento externo.
- **Recomendação:** remover cache global para dados de checkout ou fornecer uma abstração request-scoped/configurável com TTL e limites.
- **Confiança:** ALTA; **verificação pendente:** carga concorrente não executada.
- **Status pré-refatoração:** `ABERTO`.

### P2-010 LOW — Constantes mágicas e nomes pouco explícitos

- **Localização:** `src/utils.js:1-7`, `src/AppManager.js:29-32`, `src/AppManager.js:45-46`.
- **Evidência observada:** nomes como `usr`, `eml`, `pwd`, `cid` e `cc` condensam campos HTTP; porta e limites implícitos são constantes locais. Os nomes não impedem a operação, mas dificultam manutenção e mapeamento de contratos.
- **Causa e impacto:** aumenta risco de erros ao alterar payload, interface ou validação.
- **Recomendação:** usar nomes completos no contrato interno, constantes com significado e schema compartilhado.
- **Confiança:** ALTA; **verificação pendente:** nenhuma.
- **Status pré-refatoração:** `ABERTO`.

## 4. APIs deprecated e dependências

- **Uso direto de API deprecated/legada:** Não identificado com evidência suficiente no código-fonte analisado. Não há chamada direta encontrada que corresponda a API legada conhecida da versão declarada de Express ou sqlite3.
- **Dependências obsoletas/transitivas:** NÃO VERIFICADO. `package-lock.json` não foi usado para auditar advisories ou estado transitivo, e nenhuma consulta externa foi realizada nesta fase.
- **Limitações:** somente `express ^4.18.2` e `sqlite3 ^5.1.6` estão declarados. Versões instaladas e vulnerabilidades não foram verificadas.

## 5. Inventário de contratos HTTP e baseline

| Método | Rota | Autenticação atual/esperada | Contrato conhecido | Validação planejada |
| --- | --- | --- | --- | --- |
| POST | `/api/checkout` | Ausente; rota pública provavelmente pretendida | Campos legados observados: `usr`, `eml`, `pwd`, `c_id`, `cc` no exemplo; resposta esperada inferida como 200 `{ msg, enrollment_id }`; erros 400/404/500 no código | Smoke positivo e casos negativo/recusado em banco descartável; não persistir cartão real |
| GET | `/api/admin/financial-report` | Ausente; deveria exigir identidade/role administrativa | Array de cursos com `course`, `revenue`, `students`; contrato de erro NÃO VERIFICADO | Casos 401 anônimo, 403 não-admin e 200 admin |
| DELETE | `/api/users/:id` | Ausente; deveria exigir autorização | Texto fixo em sucesso; integridade de matrículas/pagamentos NÃO VERIFICADA | Casos 401 anônimo, 403 não-admin, deleção segura ou 409 por dependências |

**Comandos existentes de inicialização/teste:** `npm start` no `package.json:6-9`; `npm install` no README. Não existe script de teste identificado.

**Baseline executado nesta fase?** `NÃO`. Nenhum processo foi iniciado e nenhum endpoint foi exercitado.

## 6. Arquitetura MVC alvo

| Camada | Responsabilidade | Módulos existentes a preservar | Alterações propostas |
| --- | --- | --- | --- |
| Routes/Views | Registro HTTP, binding e serialização | `src/app.js` como composição de entrada | Criar routers; preservar rotas e métodos |
| Controllers | Orquestrar requisições e casos de uso | Nenhum separadamente | Extrair handlers de `AppManager` |
| Services | Regras de checkout, pagamento, usuário e relatório | Nenhum separadamente | Criar apenas serviços reais para workflows identificados |
| Repositories | Consultas/transações SQLite | Nenhum separadamente | Encapsular usuários, cursos, matrículas, pagamentos e auditoria |
| Models | Estrutura de domínio | Nenhum separadamente | Introduzir somente entidades/DTOs necessários |
| Config | Ambiente e segredos | `utils.js` contém config legada | Isolar porta, banco e segredo em configuração |
| Errors/Middlewares | Autenticação/erros cruzados | Nenhum | Middleware central e validação na fronteira |

**Fluxo de dependências esperado:** `Routes -> Controllers -> Services -> Repositories -> SQLite`, com `Config` e `Errors/Middlewares` compartilhados conforme necessário.

## 7. Plano de refatoração priorizado — sujeito à aprovação

| Ordem | Findings atendidos | Alteração concreta | Arquivos/camadas previstos | Critério de aceite verificável | Risco/compatibilidade |
| --- | --- | --- | --- | --- | --- |
| 1 | P2-001, P2-007 | Configurar ambiente/secret store mínimo, remover segredo do log, validar payload e impedir campos sensíveis no log | Config, routes/controllers, utils/AppManager | Secrets não aparecem em código/log; payload inválido é rejeitado; checkout positivo permanece 200 | Risco de ocultar segredo real ou quebrar nome de campos |
| 2 | P2-003 | Substituir proteção de senha por hash adaptativo com migração explícita de dados legados | Service de usuário, repository, models | Novo usuário recebe hash não reversível; login/identidade não é assumido sem fluxo existente; legado é migrado ou marcado | Compatibilidade de contas existentes NÃO definida |
| 3 | P2-005 | Tornar criação de usuário/matrícula/pagamento transacional e segura | Service/repository | Falha simulada não deixa matrícula/pagamento parcial | Pode exigir rollback em sqlite3 |
| 4 | P2-004, P2-008 | Extrair rotas/controllers/services/repositories mínimos e middleware central | src/app.js, src/AppManager.js, novas camadas | Controllers não executam SQL; routes não implementam regras; erros usam middleware | Maior risco de regressão entre callbacks |
| 5 | P2-006, P2-009 | Agrupar consulta de relatório e substituir cache global por cache ausente ou explícito | Repository/service e utils | Resultado do relatório coincide no dataset seguro; consultas não ficam dentro de loop | Compatibilidade do cache não é essencial |
| 6 | P2-002 | Proteger as rotas administrativa e de deleção com um guard explícito de papel administrativo | Middleware/config/routes | Admin autorizado recebe a resposta existente; anônimo recebe 401; autenticado sem papel recebe 403 | Contrato público atual mudará por segurança |

**Fora do escopo nesta execução:** P2-010 é de baixa prioridade e será atendido somente se não ampliar o plano.

**Preservar:** rotas atuais, métodos HTTP, campos legados de checkout e respostas positivas conhecidas por baseline seguro.

**Mudanças intencionais de contrato por segurança:** `/api/admin/financial-report` e `DELETE /api/users/:id` passarão a exigir identidade e papel administrativo: identidade ausente responde 401 e identidade autenticada sem papel administrativo responde 403. Respostas positivas para o papel administrativo serão validadas separadamente. Nenhuma alteração desses endpoints foi aprovada nesta fase até a resposta afirmativa abaixo.

**Dependências/migrações:** não deve haver upgrade amplo. Novas dependências só seriam adicionadas se necessárias e aprovadas no plano. Banco é em memória e não requer migração persistente, mas o formato legado de senha exige uma estratégia antes da implementação.

**Autenticação e compatibilidade legada:** para esta fase, o modelo mínimo será um guard HTTP de administração baseado em dois tokens descartáveis fornecidos por ambiente: `ADMIN_API_TOKEN` identifica o papel administrativo e `USER_API_TOKEN` representa uma identidade não administrativa. Não haverá tabela de usuários, login, sessões ou credenciais persistidas neste modelo. Os tokens serão usados apenas em testes isolados e não serão impressos ou commitados. Esse modelo não migra usuários existentes e não altera `/api/checkout`. Os testes cobrirão token ausente/401, token administrativo válido/200, token não administrativo válido/403 e token inválido/401. Nenhuma credencial real será usada.

**Ordem incremental:** configuração/segurança -> persistência/transações -> services -> controllers -> routes -> middleware de erros -> validação; ajustes sem ampliar o escopo.

**Condições para interromper/escalar:** contrato ou nomes de payload divergirem do baseline seguro, migração de senha puder afetar dados legados, os tokens administrativos aprovados não puderem ser fornecidos em ambiente descartável, autenticação exigir credenciais reais ou dependências não estiverem disponíveis.

## 8. Plano de validação da Fase 3

| Verificação | Comando ou procedimento previsto | Critério de sucesso |
| --- | --- | --- |
| Sintaxe/imports/build | Comando específico será escolhido após aprovação; atualmente NÃO VERIFICADO | `node --check` e imports sem erro, conforme aplicável |
| Boot | `npm start` em ambiente local com SQLite em memória e variáveis isoladas | Processo inicia e permanece disponível |
| Endpoints existentes | Smoke tests com dados descartáveis em `api.http` ou testes automatizados reproduzíveis | Checkout positivo mantém 200/shape; recusado mantém 400; relatório/deleção exigem o guard aprovado |
| Segurança | Casos anônimos/forbidden/authorized, secrets em logs e payload inválido | Secret ausente retorna 401; papel administrativo válido recebe resposta do endpoint; identidade sem papel recebe 403; nenhum secret é persistido ou impresso |
| Persistência | Falha simulada em matrícula/pagamento e deleção de usuário | Rollback ou ausência de registros parciais |
| MVC real | Inspecionar imports/chamadas e diffs | Controllers sem SQL; routes sem regras pesadas; repositories sem HTTP |

Não declarar sucesso com base apenas em compilação ou boot. O relatório positivo requer execução dos endpoints cobertos em banco descartável.

## 9. Aprovação humana obrigatória

**Status:** `AGUARDANDO_APROVACAO`

**Escopo solicitado:** somente as alterações da seção 7, com validação da seção 8. Nenhuma mudança de código, instalação de dependências, migração ou operação destrutiva foi autorizada nesta fase.

**Pergunta ao usuário:** `Phase 2 concluída. Aprova executar a Fase 3 conforme o plano apresentado? (sim/não)`
