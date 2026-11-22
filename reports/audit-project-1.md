# Relatório de Auditoria Arquitetural — code-smells-project

## 1. Identificação e escopo

| Campo | Resultado |
| --- | --- |
| Projeto | `code-smells-project` |
| Stack | Python; Flask `3.1.1` declarado em `requirements.txt` |
| Banco/ORM | SQLite via módulo `sqlite3`; sem ORM (`database.py`, `models.py`) |
| Domínio | API de e-commerce: produtos, usuários, pedidos, login e relatório de vendas |
| Arquitetura atual | Monólito Flask parcialmente modularizado: `app.py` registra rotas, `controllers.py` mistura HTTP/validação/notificações, `models.py` mistura SQL, domínio e serialização, e `database.py` mantém estado global |
| Arquivos-fonte analisados | 4 arquivos de código da aplicação (`app.py`, `controllers.py`, `models.py`, `database.py`); `README.md` e `requirements.txt` foram lidos como suporte |
| Arquivos/áreas excluídos | Dependências instaladas, banco gerado, caches e projetos irmãos |
| Data da auditoria | 2026-11-22 |

**Limites da análise:** não há testes automatizados, configuração de execução separada ou evidência de execução nesta fase. A versão do Python e o estado das dependências instaladas não foram confirmados. A análise é estática; exploração em runtime não foi executada.

## 2. Resumo executivo

| Severidade | Quantidade |
| --- | ---: |
| CRITICAL | 2 |
| HIGH | 4 |
| MEDIUM | 4 |
| LOW | 2 |
| **TOTAL** | **12** |

**Critérios acadêmicos:** **ATENDIDO**, mínimo de 5 findings distintos; **ATENDIDO**, ao menos 1 CRITICAL/HIGH; **ATENDIDO**, ao menos 2 MEDIUM; **ATENDIDO**, ao menos 2 LOW.

**Riscos principais:** execução arbitrária de SQL, injeção SQL em operações de domínio, senhas em texto puro e expostas, ausência de autenticação/autorização, fronteiras MVC inexistentes, transações incompletas e vazamento de detalhes internos.

## 3. Findings (ordenados por severidade e impacto)

### P1-001 CRITICAL — Endpoint administrativo executa SQL arbitrário

- **Localização:** `app.py:59-78`.
- **Evidência observada:** `request.get_json()` fornece o campo `sql`, que é enviado diretamente a `cursor.execute(query)`; comandos `SELECT` e comandos de escrita são aceitos.
- **Causa e impacto:** qualquer cliente que alcance a rota pode ler, alterar ou apagar dados, contornando as regras da aplicação. Não foi executada exploração nesta fase.
- **Recomendação:** remover o endpoint de produção; se uma operação administrativa for necessária, substituí-la por comandos allowlisted, protegidos por autenticação e autorização explícitas.
- **Confiança:** ALTA; **verificação pendente:** teste de acesso anônimo e confirmação em ambiente isolado.
- **Status pré-refatoração:** `ABERTO`.

### P1-002 CRITICAL — SQL construído com entrada não parametrizada

- **Localização:** `models.py:28-29`, `models.py:47-50`, `models.py:110-111`, `models.py:127-129`, `models.py:289-301`.
- **Evidência observada:** valores de IDs, nome, descrição, credenciais, categoria e termo de busca são concatenados em strings SQL antes de `execute`.
- **Causa e impacto:** entradas HTTP de produtos, usuários, login e busca podem alterar a semântica das consultas e comprometer confidencialidade e integridade.
- **Recomendação:** usar parâmetros `?` em todas as consultas; separar repositórios por agregado e validar valores na camada de serviço.
- **Confiança:** ALTA; **verificação pendente:** testes negativos de injeção para cada endpoint afetado.
- **Status pré-refatoração:** `ABERTO`.

### P1-003 HIGH — Credencial secreta hardcoded e segredo exposto no health check

- **Localização:** `app.py:6-8`, `controllers.py:276-291`.
- **Evidência observada:** `SECRET_KEY` e `DEBUG=True` estão fixos no código; a resposta de `/health` inclui `db_path`, `debug` e o valor da chave.
- **Causa e impacto:** o segredo pode ser comprometido pelo código e é retornado por uma rota pública; debug facilita exposição de informações em produção.
- **Recomendação:** ler configurações de ambiente/secret store, falhar com segurança quando segredos obrigatórios faltarem, remover segredos da resposta e desligar debug por padrão.
- **Confiança:** ALTA; **verificação pendente:** smoke test do health check sem dados sensíveis e boot com configuração ausente.
- **Status pré-refatoração:** `ABERTO`.

### P1-004 HIGH — Senhas armazenadas e serializadas em texto puro

- **Localização:** `database.py:31-32`, `database.py:73-79`, `models.py:75-103`.
- **Evidência observada:** a coluna `usuarios.senha` recebe valores diretamente; `get_todos_usuarios` e `get_usuario_por_id` incluem `senha` nos dicionários retornados.
- **Causa e impacto:** comprometimento do banco expõe credenciais reutilizáveis, e endpoints de usuários podem devolvê-las. A migração de usuários existentes ainda não foi verificada.
- **Recomendação:** usar hash adaptativo com salt, nunca serializar senha, e definir migração/rehash compatível para dados legados.
- **Confiança:** ALTA; **verificação pendente:** testes de registro/login e confirmação de que respostas não contêm senha.
- **Status pré-refatoração:** `ABERTO`.

### P1-005 HIGH — Rotas sensíveis sem autenticação ou autorização demonstrada

- **Localização:** `app.py:11-29`, `app.py:47-80`.
- **Evidência observada:** rotas de criação/alteração/exclusão, listagem de usuários/pedidos, relatório, reset de banco e execução de SQL são registradas sem middleware, decorator ou verificação de papel/propriedade.
- **Causa e impacto:** clientes não autenticados podem modificar catálogo, consultar dados e executar operações administrativas.
- **Recomendação:** introduzir identidade autenticada, autorização por papel e propriedade por recurso; operações administrativas devem responder 401/403 quando não autorizadas.
- **Confiança:** ALTA; **verificação pendente:** testes anônimos e de papéis cliente/admin.
- **Status pré-refatoração:** `ABERTO`.

### P1-006 HIGH — Módulos de rotas, controller, domínio e persistência estão acoplados

- **Localização:** `app.py:47-80`, `controllers.py:24-64`, `controllers.py:190-220`, `controllers.py:267-292`, `models.py:136-169`, `models.py:239-301`.
- **Evidência observada:** rotas executam SQL diretamente; controllers validam regras, imprimem notificações e acessam banco; `models.py` calcula total, altera estoque, monta respostas e gera relatório.
- **Causa e impacto:** não há fronteira testável entre HTTP, casos de uso e persistência; correções de segurança e mudanças de contrato ficam propensas a regressões.
- **Recomendação:** manter routes apenas para binding HTTP, controllers para orquestração, services para regras, repositories para SQL, models para dados e errors para tratamento central.
- **Confiança:** ALTA; **verificação pendente:** inspeção de imports e testes de unidade após a separação.
- **Status pré-refatoração:** `ABERTO`.

### P1-007 MEDIUM — Criação de pedido não possui unidade transacional segura

- **Localização:** `models.py:136-169`.
- **Evidência observada:** o método lê estoque, insere pedido/itens e atualiza produtos em várias operações; há retorno antecipado por produto inexistente/estoque insuficiente antes do `commit`, sem rollback explícito nem atualização condicional de estoque.
- **Causa e impacto:** falhas futuras entre escritas ou concorrência podem deixar pedido, itens e estoque inconsistentes; a corrida não foi reproduzida.
- **Recomendação:** encapsular o caso de uso em transação, usar rollback em erro e atualização condicional/controle apropriado para estoque.
- **Confiança:** ALTA para ausência de unidade explícita; **verificação pendente:** teste de rollback e concorrência em banco descartável.
- **Status pré-refatoração:** `ABERTO`.

### P1-008 MEDIUM — Consultas N+1 ao carregar pedidos

- **Localização:** `models.py:174-193`, `models.py:206-225`.
- **Evidência observada:** após listar pedidos, o código executa uma consulta para itens de cada pedido e outra para o produto de cada item.
- **Causa e impacto:** latência e número de consultas crescem com o volume de pedidos, degradando o endpoint e consumindo recursos.
- **Recomendação:** usar `JOIN`/agregação ou consultas em lote e preservar o contrato de resposta.
- **Confiança:** ALTA; **verificação pendente:** teste com dataset descartável e contagem de consultas.
- **Status pré-refatoração:** `ABERTO`.

### P1-009 MEDIUM — Validação de entrada inconsistente e incompleta

- **Localização:** `controllers.py:24-58`, `controllers.py:66-91`, `controllers.py:119-124`, `controllers.py:190-205`, `controllers.py:239-250`.
- **Evidência observada:** criação valida tamanho do nome e categoria, mas atualização não repete essas regras; preço/estoque/quantidades não têm validação de tipo e itens de pedido são encaminhados ao modelo sem validar estrutura e quantidade positiva.
- **Causa e impacto:** entradas malformadas podem produzir 500, valores inválidos ou estoque incorreto.
- **Recomendação:** schemas/validadores compartilhados na borda e invariantes no service, com limites de payload e tipos explícitos.
- **Confiança:** ALTA; **verificação pendente:** matriz de casos inválidos para criação, atualização, busca e pedido.
- **Status pré-refatoração:** `ABERTO`.

### P1-010 MEDIUM — Exceções genéricas vazam detalhes e não são tratadas centralmente

- **Localização:** `app.py:77-78`, `controllers.py:10-12`, `controllers.py:21-22`, `controllers.py:60-62`, `controllers.py:291-292`.
- **Evidência observada:** múltiplos `except Exception as e` retornam `str(e)` diretamente no JSON, com logging por `print` em alguns casos.
- **Causa e impacto:** mensagens internas podem revelar SQL e estrutura; códigos de erro são inconsistentes e diagnóstico não é estruturado.
- **Recomendação:** criar handlers centrais para erros conhecidos/desconhecidos, registrar contexto sem segredos e retornar mensagens públicas estáveis.
- **Confiança:** ALTA; **verificação pendente:** testes de erro de banco e entrada inválida.
- **Status pré-refatoração:** `ABERTO`.

### P1-011 LOW — Estado global de conexão e configuração de thread dificultam isolamento

- **Localização:** `database.py:4-11`.
- **Evidência observada:** `db_connection` é singleton global e a conexão é criada com `check_same_thread=False`; não há ciclo de vida por request nem fechamento observado.
- **Causa e impacto:** acoplamento global, isolamento ruim entre testes e risco de comportamento concorrente não controlado.
- **Recomendação:** usar conexão por contexto/request ou uma fábrica explícita e fechar recursos no teardown.
- **Confiança:** ALTA; **verificação pendente:** teste concorrente e de isolamento entre requests.
- **Status pré-refatoração:** `ABERTO`.

### P1-012 LOW — Logging operacional por `print` e duplicação de notificações

- **Localização:** `controllers.py:8-12`, `controllers.py:163-164`, `controllers.py:211-216`.
- **Evidência observada:** logs de operação e notificações simuladas são impressos diretamente pelo controller, sem logger configurado nem abstração de integração.
- **Causa e impacto:** observabilidade não estruturada, possível exposição de e-mail/identificadores e dificuldade de substituir o efeito colateral por integração real.
- **Recomendação:** usar logging estruturado com redaction e service/adapter de notificações, mantendo o controller sem efeitos colaterais.
- **Confiança:** ALTA; **verificação pendente:** inspeção de logs em ambiente de teste.
- **Status pré-refatoração:** `ABERTO`.

## 4. APIs deprecated e dependências

- **Uso direto de API deprecated/legada:** não identificado com evidência suficiente. O código usa `sqlite3` e Flask, mas não há versão de Python/runtime confirmada que permita classificar chamadas como deprecated.
- **Dependências obsoletas/transitivas:** não verificado; `requirements.txt` declara Flask `3.1.1` e Flask-CORS `5.0.1`, sem auditoria do ambiente instalado.
- **Limitações:** não foi executada auditoria de vulnerabilidades de dependências nem consultada documentação de depreciação nesta fase.

## 5. Inventário de contratos HTTP e baseline

| Método | Rota | Autenticação atual/esperada | Contrato conhecido | Validação planejada |
| --- | --- | --- | --- | --- |
| GET | `/` | Ausente / pública | 200 JSON com mensagem, versão e endpoints | smoke test 200 |
| GET | `/produtos` | Ausente / leitura pública | 200 `dados`, `sucesso` | smoke test 200 |
| GET | `/produtos/busca` | Ausente / leitura pública | 200 `dados`, `total`, `sucesso`; query `q`, `categoria`, `preco_min`, `preco_max` | casos válidos e entrada malformada |
| GET | `/produtos/<int:id>` | Ausente / leitura pública | 200 produto ou 404 | existente/inexistente |
| POST | `/produtos` | Ausente / deveria exigir papel autorizado | 201 com ID; 400 para validação | autorizado e anônimo |
| PUT | `/produtos/<int:id>` | Ausente / deveria exigir papel autorizado | 200 atualização ou 404 | autorizado e payload inválido |
| DELETE | `/produtos/<int:id>` | Ausente / deveria exigir papel autorizado | 200 exclusão ou 404 | autorizado e anônimo |
| GET | `/usuarios` | Ausente / deveria restringir dados | 200 lista, atualmente inclui senha | resposta sem credencial |
| GET | `/usuarios/<int:id>` | Ausente / deveria restringir dados | 200 usuário ou 404 | autorização e serialização |
| POST | `/usuarios` | Ausente / cadastro público esperado | 201 com ID; 400 validação | registro e senha não exposta |
| POST | `/login` | Sem sessão/token observado | 200 usuário sem senha ou 401 | credencial válida/inválida |
| POST | `/pedidos` | Ausente / deveria exigir identidade | 201 pedido; 400 erro de domínio | estoque, rollback e anônimo |
| GET | `/pedidos` | Ausente / deveria exigir papel | 200 lista | autorização |
| GET | `/pedidos/usuario/<int:usuario_id>` | Ausente / deveria exigir proprietário/admin | 200 lista | isolamento entre usuários |
| PUT | `/pedidos/<int:pedido_id>/status` | Ausente / deveria exigir papel | 200 ou 400 status inválido | autorização e status |
| GET | `/relatorios/vendas` | Ausente / deveria exigir papel | 200 relatório | acesso anônimo negado |
| GET | `/health` | Ausente / pública sem segredos | 200 status e contagens, atualmente inclui configuração sensível | resposta redigida |
| POST | `/admin/reset-db` | Ausente / somente admin | 200 e apaga dados | não autorizado deve ser negado |
| POST | `/admin/query` | Ausente / deve ser removida | 200/400/500 conforme query arbitrária | endpoint removido ou allowlist |

**Comandos existentes de inicialização/teste:** `pip install -r requirements.txt` e `python app.py`, documentados em `README.md`. Não há comando de testes identificado.

**Baseline executado nesta fase?** `NÃO`; a Fase 2 foi somente inspeção.

## 6. Arquitetura MVC alvo

| Camada | Responsabilidade | Módulos existentes a preservar | Alterações propostas |
| --- | --- | --- | --- |
| Routes/Views | HTTP, binding e serialização | regras de `app.py` | mover registros para blueprints/routes finas; remover SQL das rotas |
| Controllers | Orquestração do caso de uso | handlers de `controllers.py` | manter contratos e delegar para services; retirar SQL, regras e notificações |
| Services | Regras de negócio | validações e fluxo de pedidos existentes | extrair produto, usuário, pedido e relatório |
| Repositories | Persistência, consultas e transações | SQL de `models.py` | parametrizar queries, transações e consultas em lote |
| Models | Entidades/estrutura de domínio | tabelas e formas de dados atuais | separar representação de domínio de serialização e senha |
| Config | Ambiente e segredos | composição em `app.py` | configuração por ambiente, sem segredo hardcoded |
| Errors/Middlewares | Erros, CORS e proteção | CORS existente | handlers centralizados e autenticação/autorização |

**Fluxo esperado:** `Routes -> Controllers -> Services -> Repositories -> Models/DB`. O entry point permanece `app.py`, que deverá criar configuração, dependências e aplicação.

## 7. Plano de refatoração priorizado — sujeito à aprovação

| Ordem | Findings atendidos | Alteração concreta | Arquivos/camadas previstos | Critério de aceite verificável | Risco/compatibilidade |
| --- | --- | --- | --- | --- | --- |
| 1 | P1-001, P1-003, P1-005 | Remover/fechar endpoints administrativos, configurar segredo por ambiente, desligar debug padrão e adicionar autorização | `app.py`, config, middleware | anônimo recebe 401/403; health não expõe segredos | mudança intencional de segurança |
| 2 | P1-002, P1-004 | Extrair repositories com queries parametrizadas e hash adaptativo sem serializar senha; preservar credenciais legadas por verificação compatível e rehash gradual no login, sem imprimir ou devolver a senha | repositories, services, models, config de autenticação | testes de injeção falham com segurança; login legado válido continua funcionando e credenciais novas usam hash; respostas nunca contêm senha | migração de dados legados; não fazer conversão destrutiva nem exigir reset em massa |
| 3 | P1-006, P1-009, P1-010 | Separar services/controllers/routes, validação compartilhada e erros centrais | routes, controllers, services, errors | controllers não importam SQL; respostas de erro são estáveis | risco de alteração de mensagens |
| 4 | P1-007, P1-008, P1-011 | Corrigir unidade transacional de pedidos, consultas em lote e ciclo de vida da conexão | repositories/services/database | rollback e estoque consistente; consultas não N+1; testes isolados | risco de concorrência e dados existentes |
| 5 | P1-012 | Substituir `print` por logger e isolar notificações | services/adapters/config | logs sem credenciais e efeitos colaterais fora do controller | integração real não disponível |

**Provisionamento seguro de usuários de teste:** antes dos testes autenticados, criar usuários descartáveis em banco SQLite temporário por fixture/script de teste, usando credenciais fornecidas somente por variáveis de ambiente do processo de teste. Os usuários deverão representar ao menos os papéis `admin` e `cliente`; nenhuma credencial de produção ou senha literal será adicionada ao código, relatório ou banco persistente.

**Compatibilidade de credenciais legadas:** como o banco atual contém registros legados em formato não-hash, a estratégia aprovada é detectar o formato legado somente no serviço de autenticação, permitir login válido durante a transição, rehashar a credencial após autenticação bem-sucedida e nunca expor o valor legado. Registros inválidos não serão convertidos silenciosamente; se a estratégia não puder ser implementada com segurança sem conhecer o formato dos dados reais, a migração será marcada como pendente e a mudança de autenticação ficará fora do escopo até decisão explícita.

**Fora do escopo nesta execução:** auditoria de dependências transitivas e integração real de e-mail/SMS/push, por ausência de evidência e infraestrutura.

**Preservar:** rotas, métodos e formatos de resposta legítimos, salvo respostas 401/403 e remoção do endpoint arbitrário por segurança.

**Mudanças intencionais de contrato por segurança:** `/admin/query` será removido ou indisponibilizado; rotas administrativas e mutações passarão a exigir autenticação/autorização; `/health` deixará de retornar configuração sensível; respostas de usuário deixarão de conter senha.

**Dependências/migrações:** evitar novas dependências se possível; usar mecanismo de hash adaptativo já disponível ou justificar qualquer dependência nova. Não executar migração destrutiva, reset de usuários ou alteração do banco persistente; usar somente banco descartável/fixture isolado. A compatibilidade de registros legados deve ser validada antes de declarar a autenticação concluída.

**Condições para interromper/escalar:** incompatibilidade de dados legados, necessidade de alterar contratos fora deste plano, ausência de credenciais de teste ou falha que exija operação destrutiva.

## 8. Plano de validação da Fase 3

| Verificação | Comando ou procedimento previsto | Critério de sucesso |
| --- | --- | --- |
| Sintaxe/imports | `python -m compileall .` no projeto, excluindo banco gerado | sem erro |
| Inicialização real | executar `python app.py` a partir de `code-smells-project` com configuração de teste e banco SQLite descartável; confirmar processo responsivo e encerrá-lo de forma controlada após os testes | aplicação realmente inicia, atende uma requisição e não usa debug/segredo inseguro por padrão |
| Provisionamento de teste | criar, via fixture/script temporário e variáveis de ambiente, usuários descartáveis `admin` e `cliente` com papéis distintos | usuários podem autenticar sem credenciais hardcoded, sem tocar em dados de produção |
| Autenticação positiva | login com usuário de teste válido; operação permitida de admin e operação permitida do cliente conforme o contrato aprovado; login de credencial legada válida, quando disponível no fixture | 200 no login válido; identidade/papel corretos; operações autorizadas funcionam; senha não aparece na resposta/log |
| Autenticação negativa | login com senha inválida e usuário inexistente; chamadas anônimas a rotas protegidas; cliente tentando operação/admin ou recurso de outro usuário | 401/403 apropriados, sem alteração de dados e sem distinção indevida entre credenciais inválidas |
| Endpoints existentes | Flask test client e smoke tests HTTP contra a aplicação iniciada, cobrindo cada método/rota inventariada quando seguro, com fixtures descartáveis | status, campos e efeitos legítimos preservados; mudanças de segurança documentadas; rotas destrutivas não executadas contra dados reais |
| Segurança de entrada | payloads de injeção nos campos/consultas afetados e tentativa de uso do endpoint administrativo removido/fechado | nenhuma execução arbitrária; respostas seguras e dados íntegros |
| Persistência | pedido válido, estoque insuficiente e falha intermediária | rollback e integridade |
| MVC real | inspeção dos imports e call paths efetivos após a refatoração, complementada por testes de camada | routes fazem apenas HTTP/binding; controllers não executam SQL nem abrem conexão; services concentram regras; repositories concentram persistência/transações; repositories não retornam respostas HTTP |

Sem testes automatizados existentes, será criado apenas o suporte mínimo e descartável necessário para smoke tests e casos positivos/negativos durante a Fase 3. O resultado final deverá registrar comandos realmente executados, startup real, endpoints cobertos, usuários de teste provisionados, compatibilidade legada verificada ou pendente e qualquer endpoint não exercitado.

## 9. Aprovação humana obrigatória

**Status:** `AGUARDANDO_APROVACAO`

**Escopo solicitado:** somente as alterações da seção 7, com validação da seção 8. Nenhuma mudança de código, instalação de dependências, migração ou operação destrutiva foi autorizada nesta fase.

**Pergunta ao usuário:** `Phase 2 concluída. Aprova executar a Fase 3 conforme o plano apresentado? (sim/não)`
