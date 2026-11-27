    # Relatório de Auditoria Arquitetural — task-manager-api

    ## 1. Identificação e escopo

    | Campo | Resultado |
    | --- | --- |
    | Projeto | `task-manager-api` |
    | Stack | Python (versão não identificada), Flask `3.0.0`, Flask-SQLAlchemy `3.1.1`, Flask-CORS `4.0.0` |
    | Banco/ORM | SQLite (`sqlite:///tasks.db`) / SQLAlchemy via Flask-SQLAlchemy |
    | Domínio | Gerenciamento de tarefas, usuários e categorias, com consultas e relatórios |
    | Arquitetura atual | `app.py` compõe a aplicação; existem `routes/`, `models/`, `services/` e `utils/`. As rotas fazem consultas, persistência, validação e cálculos diretamente; não foram encontrados controllers nem repositories. |
    | Arquivos-fonte analisados | 11 arquivos Python lidos de 15 arquivos Python encontrados; também foram lidos `README.md` e `requirements.txt`. |
    | Arquivos/áreas excluídos | `.git`, `.venv`, `__pycache__`, arquivos gerados e conteúdo de dependências; arquivos `__init__.py` e instruções internas em `.github/skills/` não foram analisados como código da aplicação. |
    | Data da auditoria | 2026-11-22 |

    **Dependências diretas declaradas:** Flask, Flask-SQLAlchemy, Flask-CORS, Marshmallow, Requests e python-dotenv (`requirements.txt`). A versão efetivamente resolvida de SQLAlchemy e as versões instaladas não foram verificadas.

    **Limites da análise:** inspeção estática; a aplicação e os endpoints não foram executados. Não foram encontrados arquivos de teste automatizado. Não foram verificadas a validade das credenciais SMTP configuradas, a exposição da aplicação em ambiente implantado, nem as políticas de acesso pretendidas para cada papel.

    ## 2. Resumo executivo

    | Severidade | Quantidade |
    | --- | ---: |
    | CRITICAL | 1 |
    | HIGH | 2 |
    | MEDIUM | 4 |
    | LOW | 2 |
    | **TOTAL** | **9** |

    **Critérios acadêmicos:** mínimo de 5 findings distintos — **ATENDIDO**; ao menos 1 CRITICAL ou HIGH — **ATENDIDO**; ao menos 2 MEDIUM — **ATENDIDO**; ao menos 2 LOW — **ATENDIDO**.

    **Riscos principais:** respostas incluem hashes MD5 de senhas; as rotas não demonstram autenticação ou autorização e o token de login é previsível; as camadas HTTP e persistência estão misturadas; existem credenciais fixas, consultas repetidas, validação incompleta e um seed que apaga os dados antes de repopular.

    ## 3. Findings (ordenados por severidade e impacto)

    ### P3-001 CRITICAL — Hash de senha MD5 incluído em respostas da API

    - **Localização:** `models/user.py:20-31`; `routes/user_routes.py:27-39, 185-212`.
    - **Evidência observada:** `User.to_dict()` inclui o campo `password` (linha 21). O valor é produzido por MD5 em `set_password()` e comparado com MD5 em `check_password()` (linhas 27-31). A rota de detalhe do usuário e a resposta de login serializam `user.to_dict()`. A inspeção estática confirma o fluxo no código; não foi feita chamada HTTP.
    - **Causa e impacto:** hashes MD5 sem sal e de cálculo rápido podem ser testados offline, e são enviados em respostas. Como as rotas não mostram uma guarda de autenticação, um chamador sem identidade verificada pode obter esse campo pelo detalhe de usuário.
    - **Recomendação:** nunca serializar credenciais; adotar hash adaptativo e comparação segura. Manter compatibilidade verificando hashes legados no login e regravando-os no novo formato somente após autenticação válida.
    - **Confiança:** ALTA; **verificação pendente:** testar respostas de detalhe/login e migração de usuário legado em banco descartável.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-002 HIGH — Operações sem autorização e token de login não verificável

    - **Localização:** `routes/user_routes.py:42-53, 78, 92-125, 185-212`; declarações de rotas em `routes/task_routes.py:11-12, 85-86, 225-226` e `routes/report_routes.py:12-13, 167-168, 211-212`.
    - **Evidência observada:** cadastro permite informar `role`, atualização permite alterá-lo e a resposta de login constrói `fake-jwt-token-<id>`. Não foram encontrados decorators ou middleware de autenticação/autorização nas rotas examinadas. Assim, operações de alteração/exclusão e relatórios não demonstram exigir identidade ou papel apropriado.
    - **Causa e impacto:** um token previsível sem validação não estabelece identidade. Na forma atual, um chamador pode alcançar operações e relatórios sem que o código observado verifique propriedade do recurso ou papel. A política esperada para `user`, `manager` e `admin` não está documentada.
    - **Recomendação:** definir primeiro as regras de acesso por papel e propriedade; então emitir credencial assinada/verificável, proteger rotas e validar autorização por recurso. Não permitir que cadastro público conceda privilégios administrativos.
    - **Confiança:** ALTA quanto à ausência de guardas nas rotas examinadas; **verificação pendente:** validar política de papéis e testes positivos/negativos de acesso.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-003 HIGH — Rotas concentram HTTP, regras e persistência

    - **Localização:** `routes/task_routes.py:11-62, 85-154, 156-223`; `routes/report_routes.py:12-98, 167-221`.
    - **Evidência observada:** handlers consultam e alteram modelos via `query`/`db.session`, validam dados e calculam campos de resposta. `summary_report()` coordena consultas e regras de relatório diretamente. A árvore contém `routes/`, `models/` e `services/`, mas nenhum módulo de controllers ou repositories foi encontrado; o serviço de notificação não é usado pelos handlers examinados.
    - **Causa e impacto:** responsabilidades de transporte, caso de uso e acesso a dados estão acopladas aos handlers, elevando o risco de regressões e dificultando testes isolados. Diretórios existentes, por si sós, não fornecem separação MVC efetiva.
    - **Recomendação:** separar gradualmente handlers HTTP, orquestração de casos de uso, regras de negócio e persistência; criar somente camadas que tenham responsabilidade real. Manter modelos como entidades/relacionamentos e não mover respostas HTTP para repositories.
    - **Confiança:** ALTA; **verificação pendente:** inspeção dos imports/chamadas após a refatoração e testes de contrato.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-004 MEDIUM — Configuração contém chave e credenciais fixas

    - **Localização:** `app.py:11-13`; `services/notification_service.py:7-19`.
    - **Evidência observada:** URI SQLite e `SECRET_KEY` são atribuídas diretamente na configuração da aplicação. O serviço de notificação guarda usuário/senha fixos e usa esses valores em `server.login()`. Não foi localizada chamada ou instanciação do serviço no restante do código examinado; a validade dos valores não foi verificada e seus conteúdos são omitidos neste relatório.
    - **Causa e impacto:** valores de configuração sensíveis permanecem no código-fonte. Se forem credenciais reais e o serviço for utilizado, podem ser expostos; uma chave fixa compromete recursos que dependam de assinatura de sessão.
    - **Recomendação:** carregar segredos do ambiente ou de um secret store, falhar explicitamente quando uma chave obrigatória estiver ausente e não exigir credenciais de e-mail quando a integração não for usada. Não versionar arquivos com valores reais.
    - **Confiança:** ALTA quanto aos valores fixos no código; MÉDIA quanto à exploração/uso, pois o serviço de e-mail não foi conectado a uma rota na inspeção.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-005 MEDIUM — Consultas repetidas por item em listagens e relatórios

    - **Localização:** `routes/task_routes.py:14-16, 40-53`; `routes/report_routes.py:53-61, 159-163`.
    - **Evidência observada:** `get_tasks()` carrega todas as tarefas e consulta usuário e categoria dentro do loop. `summary_report()` carrega usuários e executa uma consulta de tarefas por usuário; a listagem de categorias também conta tarefas com consulta por categoria.
    - **Causa e impacto:** o número de consultas cresce com a quantidade de tarefas, usuários ou categorias, aumentando latência e carga do banco. Não foi realizado benchmark.
    - **Recomendação:** usar relacionamentos com carregamento apropriado e agregações agrupadas no banco/repository; preservar formato e conteúdo das respostas atuais. A paginação deve ser tratada separadamente caso altere o contrato.
    - **Confiança:** ALTA para o padrão de consultas; **verificação pendente:** medir consultas e latência com dados descartáveis representativos.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-006 MEDIUM — Tipos de entrada inválidos podem gerar erro 500

    - **Localização:** `routes/task_routes.py:104-115, 240-265`; `routes/report_routes.py:190-204`.
    - **Evidência observada:** a prioridade é comparada com inteiros sem validar o tipo; busca converte `priority` e `user_id` para inteiro sem capturar falhas de conversão. `update_category()` usa o corpo JSON sem verificar se é objeto/não nulo antes de testar campos. O resultado de erro HTTP foi inferido do fluxo; não foi executado.
    - **Causa e impacto:** payloads ou parâmetros malformados podem levantar exceções não tratadas e produzir erro interno em vez de resposta de validação consistente.
    - **Recomendação:** validar tipos, limites e estrutura na fronteira HTTP com schemas (Marshmallow já está declarado), retornar 400 para entrada inválida e consolidar tratamento de exceções sem ocultar falhas de persistência.
    - **Confiança:** ALTA para os caminhos sem validação; **verificação pendente:** testes com tipos incorretos, JSON nulo/incompatível e parâmetros não numéricos.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-007 MEDIUM — Seed apaga dados existentes antes de repopular

    - **Localização:** `seed.py:9-14`.
    - **Evidência observada:** `seed_data()` executa `delete()` para todas as tarefas, usuários e categorias e confirma a transação antes de criar os dados de exemplo.
    - **Causa e impacto:** executar novamente o comando documentado para popular o banco remove os registros atuais; uma falha posterior também pode deixar o banco sem os dados anteriores.
    - **Recomendação:** tornar a carga inicial não destrutiva por padrão; exigir opção explícita de reset para apagar dados e limitar esse modo a banco descartável/desenvolvimento.
    - **Confiança:** ALTA para a operação de exclusão; **verificação pendente:** teste de comportamento idempotente e do modo explícito de reset em SQLite temporário.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-008 LOW — Regra de tarefa atrasada repetida em várias camadas

    - **Localização:** `models/task.py:50-64`; `routes/task_routes.py:30-39, 70-80, 284-290`; `routes/user_routes.py:171-180`; `routes/report_routes.py:34-44, 132-139`.
    - **Evidência observada:** o modelo oferece `is_overdue()`, enquanto handlers e relatórios repetem comparações de prazo e estado para calcular o mesmo conceito.
    - **Causa e impacto:** mudanças na regra podem divergir entre endpoints e relatórios. Não foi observada divergência funcional executando a aplicação.
    - **Recomendação:** reutilizar uma regra de domínio comum nos pontos que precisam do indicador e testar os estados concluído/cancelado e prazo ausente.
    - **Confiança:** ALTA para a duplicação; **verificação pendente:** teste de equivalência da regra atual.
    - **Status pré-refatoração:** `ABERTO`.

    ### P3-009 LOW — Imports não utilizados em módulos da aplicação

    - **Localização:** `app.py:7`; `routes/task_routes.py:7`; `routes/user_routes.py:6`; `routes/report_routes.py:7-8`; `models/task.py:3`.
    - **Evidência observada:** a inspeção dos módulos encontrou imports não referenciados, incluindo `os`, `sys`, `json` e `time`, além de helpers importados em `report_routes.py` sem chamadas no arquivo.
    - **Causa e impacto:** ruído de manutenção e dependências aparentes que não correspondem ao uso atual; impacto operacional baixo.
    - **Recomendação:** remover imports comprovadamente não utilizados ao tocar nos módulos e executar linter/análise estática existente, se disponível.
    - **Confiança:** MÉDIA; **verificação pendente:** confirmação automática por linter (nenhum comando de lint foi identificado).
    - **Status pré-refatoração:** `ABERTO`.

    ## 4. APIs deprecated e dependências

    - **Uso direto candidato a API deprecated/legada:** `Model.query.get(...)` ocorre em `routes/task_routes.py`, `routes/user_routes.py` e `routes/report_routes.py` (por exemplo, `task_routes.py:67`, `user_routes.py:29`, `report_routes.py:105`). A versão resolvida de SQLAlchemy não está fixada diretamente em `requirements.txt` nem foi consultada; portanto, o status de depreciação **requer verificação** e não é classificado como finding confirmado. Verificar a versão efetiva e a documentação correspondente antes de substituir por `db.session.get(...)`.
    - **Dependências obsoletas/transitivas:** não verificadas; não foi executada auditoria de dependências.
    - **Limitações:** `requirements.txt` fixa versões das dependências diretas, mas não registra o ambiente instalado nem uma versão direta de SQLAlchemy.

    ## 5. Inventário de contratos HTTP e baseline

    Nas rotas examinadas não foram observadas guards de autenticação/autorização. Os contratos abaixo são inferidos dos handlers, não exercitados. As respostas listadas são formatos/status observados no código.

    | Método | Rota | Autenticação atual/esperada | Contrato conhecido | Validação planejada |
    | --- | --- | --- | --- | --- |
    | GET | `/` | Sem guarda observada | 200; objeto com mensagem e versão | Smoke test de resposta |
    | GET | `/health` | Sem guarda observada | 200; objeto com status e timestamp | Smoke test de resposta |
    | GET | `/tasks` | Sem guarda observada | 200; lista de tarefas com usuário/categoria e indicador overdue | Lista vazia e dados de fixture; formato preservado |
    | GET | `/tasks/<task_id>` | Sem guarda observada | 200; tarefa e overdue; 404 se inexistente | Caso existente e inexistente |
    | POST | `/tasks` | Sem guarda observada | 201; tarefa; 400 para dados/validações, 404 para associação inexistente | Criação válida e payloads inválidos |
    | PUT | `/tasks/<task_id>` | Sem guarda observada | 200; tarefa; 400/404/500 conforme handler | Atualização válida, inválida e ID inexistente |
    | DELETE | `/tasks/<task_id>` | Sem guarda observada | 200; mensagem; 404 se inexistente | Exclusão em DB descartável |
    | GET | `/tasks/search` | Sem guarda observada | 200; lista; parâmetros `q`, `status`, `priority`, `user_id` | Filtros válidos e parâmetros malformados |
    | GET | `/tasks/stats` | Sem guarda observada | 200; contagens e completion rate | Valores com dataset de teste |
    | GET | `/users` | Sem guarda observada | 200; lista com dados de perfil e contagem de tarefas | Garantir ausência de credenciais |
    | GET | `/users/<user_id>` | Sem guarda observada | 200; usuário serializado e tarefas; 404 se inexistente | Garantir ausência de credenciais; existente/inexistente |
    | POST | `/users` | Sem guarda observada | 201; usuário serializado; 400/409/500 | Cadastro válido, inválido e email duplicado |
    | PUT | `/users/<user_id>` | Sem guarda observada | 200; usuário serializado; 400/404/409/500 | Atualização válida/inválida e compatibilidade de senha |
    | DELETE | `/users/<user_id>` | Sem guarda observada | 200; mensagem; 404/500; handler também remove tarefas associadas | Exclusão com fixture e integridade referencial |
    | GET | `/users/<user_id>/tasks` | Sem guarda observada | 200; lista de tarefas; 404 se usuário inexistente | Usuário existente/inexistente |
    | POST | `/login` | Endpoint de login; token retornado não é verificável no código observado | 200 com mensagem, usuário e token; 400/401/403 para falhas | Login válido/inválido/inativo; compatibilidade de hash legado |
    | GET | `/reports/summary` | Sem guarda observada | 200; resumo, atividade e produtividade por usuário | Contrato e agregações com fixture |
    | GET | `/reports/user/<user_id>` | Sem guarda observada | 200; dados do usuário e estatísticas; 404 se inexistente | Usuário existente/inexistente |
    | GET | `/categories` | Sem guarda observada | 200; categorias com contagem de tarefas | Lista e contagens com fixture |
    | POST | `/categories` | Sem guarda observada | 201; categoria; 400/500 | Criação válida e corpo inválido |
    | PUT | `/categories/<cat_id>` | Sem guarda observada | 200; categoria; 404/500 | Atualização válida, corpo inválido e ID inexistente |
    | DELETE | `/categories/<cat_id>` | Sem guarda observada | 200; mensagem; 404/500 | Exclusão em DB descartável |

    **Comandos existentes de inicialização/teste:** o README documenta `pip install -r requirements.txt`, `python seed.py` e `python app.py`. Nenhum comando de teste automatizado foi identificado; nenhum desses comandos foi executado nesta fase.

    **Baseline executado nesta fase?** `NÃO`; nenhuma rota, banco ou seed foi executado.

    ## 6. Arquitetura MVC alvo

    | Camada | Responsabilidade | Módulos existentes a preservar | Alterações propostas |
    | --- | --- | --- | --- |
    | Routes/Views | HTTP, binding e serialização | `routes/` e blueprints atuais | Manter contratos e delegar casos de uso; validação de entrada na fronteira |
    | Controllers | Orquestração do caso de uso | Não encontrados | Introduzir controllers onde se justifique pela lógica atual nas rotas |
    | Services | Regras de negócio | `services/notification_service.py` | Reutilizar serviço existente somente se integração for necessária; mover regras e relatórios dos handlers |
    | Repositories | Persistência, consultas e transações | `database.py` e SQLAlchemy atual | Isolar consultas e operações repetidas; garantir transações em repositories/use cases conforme necessário |
    | Models | Entidades/estrutura de domínio | `models/` | Manter entidades e relacionamentos; remover credenciais de serialização e centralizar regra de overdue |
    | Config | Ambiente e segredos | Configuração atual em `app.py` | Extrair configuração de ambiente, mantendo SQLite local como padrão compatível quando seguro |
    | Errors/Middlewares | Erros e proteção transversal | Nenhum handler central identificado | Respostas JSON consistentes e mecanismo de autenticação/autorização após definição da política de acesso |

    **Fluxo esperado:** `Routes -> Controllers -> Services -> Repositories -> Models/DB`. `app.py` permanece como entry point/composição da aplicação; configuração e dependências devem ser fornecidas ali sem criar camadas vazias.

    ## 7. Plano de refatoração priorizado — sujeito à aprovação

    | Ordem | Findings atendidos | Alteração concreta | Arquivos/camadas previstos | Critério de aceite verificável | Risco/compatibilidade |
    | ---: | --- | --- | --- | --- | --- |
    | 1 | P3-001 | Remover `password` de toda serialização pública; substituir MD5 por hash adaptativo com verificação temporária de hashes legados e rehash após login válido | `models/user.py`, `routes/user_routes.py`, testes | Respostas de perfil/login não contêm senha/hash; login válido com hash atual e registro legado; senha incorreta rejeitada | Mudança intencional de resposta para remover campo sensível; credenciais legadas continuam utilizáveis durante migração |
    | 2 | P3-004 | Mover chave e configuração SMTP para ambiente/secret store, com falha explícita para segredos necessários e sem exibir valores em logs | Configuração e `services/notification_service.py` | Busca estática sem credenciais fixas; aplicação ou integração falha claramente quando configuração obrigatória está ausente | SMTP não possui uso observado; manter integração opcional até ser chamada |
    | 3 | P3-003, P3-005 | Separar operações de domínio/consultas dos handlers e eliminar consultas por item em relatórios/listagens, preservando respostas | `routes/`, novos controllers/services/repositories justificados, `models/` | Inspeção dos imports confirma limites; testes mantêm contratos e demonstram consultas agrupadas/eager loading | Alterações internas em múltiplos endpoints; não introduzir paginação incompatível nesta etapa |
    | 4 | P3-006 | Validar payloads e parâmetros tipados; centralizar erros JSON sem converter falhas inesperadas em sucesso | Schemas (Marshmallow já declarado), controllers e handler de erros | Entrada malformada retorna 400; casos válidos mantêm status e formato existentes; exceções inesperadas mantêm erro explícito e log seguro | Pode padronizar status de erro onde hoje há 500; mudança intencional para erros de entrada |
    | 5 | P3-007 | Fazer seed não destrutivo por padrão e exigir opção explícita para reset | `seed.py`, documentação | Executar seed padrão não apaga registros existentes; reset explícito só opera no banco de teste/desenvolvimento confirmado | Mudança de comportamento do comando seed; preservar instrução de setup inicial |
    | 6 | P3-008, P3-009 | Reutilizar a regra de overdue e remover imports sem uso comprovado | `models/task.py`, rotas e módulos afetados | Testes de equivalência da regra para vencida, concluída, cancelada e sem prazo; lint/import check disponível | Baixo; preservar os valores atuais de overdue |

    **Fora do escopo nesta execução:** P3-002 (enforcement de autenticação/autorização) fica pendente de definição dos acessos de `user`, `manager` e `admin`, das regras de propriedade de tarefa e do acesso a usuários/categorias/relatórios. Não é seguro inventar essa política nem proteger parcialmente endpoints sem saber os fluxos legítimos. O token fake e as rotas sem guards permanecem risco conhecido até essa decisão.

    **Preservar:** rotas, métodos, regras de negócio e formatos de resposta legítimos; manter login e registros existentes utilizáveis com migração gradual de hashes. Remover o campo de senha/hash é mudança de segurança intencional.

    **Mudanças intencionais de contrato por segurança:** remover `password`/hash das respostas de `GET /users/<user_id>`, `POST /users`, `PUT /users/<user_id>` e `POST /login`. Mudanças de 401/403 para endpoints além do login ficam fora do escopo até a política de autorização ser aprovada.

    **Dependências/migrações:** evitar upgrades amplos e novas dependências. Usar mecanismo de hash já disponível no ecossistema Flask após confirmar compatibilidade; verificar versão real de SQLAlchemy antes de tratar `Query.get()` como deprecated. Migração de hash é gradual por login válido; sem reset em massa de senhas.

    **Authentication and legacy-data compatibility:** testes devem usar SQLite descartável e usuário de fixture criado sem credenciais de produção; nenhum usuário administrador deve ser provisionado por cadastro público. Usuários com hash legado devem autenticar com a senha válida existente e ter hash atualizado após sucesso; credencial inválida deve continuar sendo rejeitada. Testar login válido/inválido/inativo e remoção do hash nas respostas. A política para autorização de operações protegidas é uma decisão pendente e excluída do escopo até esclarecimento.

    **Ordem incremental:** baseline seguro e fixture descartável -> serializers/hash -> configuração -> consultas/repositories e serviços -> controllers/routes -> validação/erros -> seed -> testes de regressão.

    **Condições para interromper/escalar:** necessidade de reset de senha ou migração destrutiva; incompatibilidade de dados legados; exigência de nova dependência; indisponibilidade de chave de teste; necessidade de decidir regras de papel/propriedade; mudança incompatível de contrato além da remoção do hash explicitamente planejada.

    ## 8. Plano de validação da Fase 3

    | Verificação | Comando ou procedimento previsto | Critério de sucesso |
    | --- | --- | --- |
    | Sintaxe/imports/build | `python -m compileall` no projeto; selecionar linter somente se disponível | Sem erros de sintaxe/import |
    | Boot | `python app.py` com configuração e SQLite temporários, não banco de usuário | Processo inicia sem segredo fixo e sem alterar banco existente |
    | Endpoints existentes | Flask test client ou smoke tests com fixtures isoladas para as 22 rotas inventariadas | Status, campos e contratos preservados, exceto remoção aprovada de hash |
    | Segurança | Testes de login válido/inválido/inativo, ausência de senha/hash nas respostas e verificação de usuário legado | Sucesso para credencial legítima; rejeição para inválida/inativa; nenhum hash exposto |
    | Autorização | **PENDENTE de política** para papéis, propriedade e acesso a relatórios | Não declarar autorização corrigida até definir e testar sucesso autorizado e rejeições anônimas/proibidas |
    | Persistência | Seed padrão e reset explícito em banco SQLite temporário; rollback em falhas simuladas | Seed padrão preserva registros; reset isolado e explícito; sem estado parcial |
    | MVC real | Inspecionar imports/chamadas e testes de camada | Routes sem SQL/regras substantivas; controllers sem SQL; repositories sem respostas HTTP |

    Não há testes automatizados identificados na base; a cobertura deve ser criada para os comportamentos alterados antes de afirmar validação de regressão.

    ## 9. Aprovação humana obrigatória

    **Status:** `AGUARDANDO_APROVACAO`

    **Escopo solicitado:** somente as alterações da seção 7, respeitando a política de autorização ainda pendente e a validação da seção 8. Nenhuma alteração de código, instalação de dependências, migração ou operação destrutiva foi executada nesta fase.

    **Pergunta ao usuário:** `Phase 2 concluída. Aprova executar a Fase 3 conforme o plano apresentado? (sim/não)`

    ## PHASE 3: REFACTORING RESULT

    **Aprovação:** `SIM`, recebida explicitamente após a Fase 2.

    **Status final:** `PARCIALMENTE_CONCLUIDA`.

    ### Estrutura antes/depois

    - **Antes:** `app.py` configurava segredos diretamente; rotas executavam consultas, validações e regras; não havia controllers nem repositories; o modelo serializava hash de senha.
    - **Depois:** configuração central em `config.py`; `create_app()` compõe a aplicação e centraliza erros; `GET /tasks` segue `route -> controller -> service -> repository`; repositories agrupam consultas usadas pelos relatórios; regra overdue reutiliza o modelo; demais endpoints mantêm suas rotas e handlers.

    ### Findings

    | ID | Resultado | Evidência do resultado |
    | --- | --- | --- |
    | P3-001 | RESOLVIDO | `User.to_dict()` não serializa senha; novas senhas usam hash adaptativo; hashes MD5 legados são verificados e atualizados no login válido. Teste verifica login válido/inválido e ausência do campo nas respostas. |
    | P3-002 | DEFERIDO | Não foram adicionadas guards nem autorização: regras de papéis/propriedade continuam sem definição; login ainda retorna token não verificável. É risco conhecido e não resolvido. |
    | P3-003 | PARCIALMENTE_RESOLVIDO | A listagem de tarefas tem fluxo MVC real e os repositories isolam consultas agregadas; outras rotas ainda misturam HTTP, regras e ORM. |
    | P3-004 | RESOLVIDO | `SECRET_KEY` é obrigatória via ambiente; credenciais SMTP fixas foram removidas e a integração exige configuração somente quando chamada. |
    | P3-005 | RESOLVIDO | Carregamento eager em tarefas/usuários e contagens agrupadas para resumo e categorias removem as consultas por item identificadas. Não foi realizado benchmark. |
    | P3-006 | PARCIALMENTE_RESOLVIDO | Foram adicionadas validações de tipo/forma em tarefas, busca e atualização de categoria. Ainda não há schemas compartilhados para todos os campos e endpoints. |
    | P3-007 | RESOLVIDO | Seed padrão recusa banco não vazio; reset é opção explícita e exclusões/repovoamento ficam na mesma transação com rollback em falha. |
    | P3-008 | RESOLVIDO | Listagens, estatísticas e relatórios reutilizam `Task.is_overdue()`. |
    | P3-009 | RESOLVIDO | Imports sem uso citados foram removidos dos módulos afetados. |

    ### Validação executada

    - `python -m compileall -q task-manager-api` — **PASSOU**.
    - `python -m unittest discover -s tests -v` (executado no diretório `task-manager-api`) — **PASSOU**, 6 testes.
    - `test_existing_endpoint_contracts_smoke` — exercitou as 22 combinações de método/rota inventariadas com SQLite em memória; todos os status esperados passaram.
    - Inicialização real com `SECRET_KEY` de teste, `DATABASE_URL=sqlite://` e `PORT=51827` — **PASSOU**; `/health` e `/` responderam 200. Processo encerrado ao fim do smoke test.
    - `git diff --check` — **PASSOU**.
    - Ao instalar as dependências declaradas para viabilizar os testes, o ambiente resolveu SQLAlchemy `2.1.9` e Python `3.12`. `Query.get()` foi trocado por `db.session.get()` e `datetime.utcnow()` por helper que mantém timestamps UTC ingênuos, compatíveis com o armazenamento atual. Busca final não encontrou essas APIs nem as credenciais fixas inspecionadas.

    **Baseline anterior às alterações:** não executado. A dependência Flask-SQLAlchemy estava ausente, e a inicialização original criava o banco SQLite local; o baseline de runtime foi substituído por testes isolados após a criação da fábrica de aplicação.

    ### Contratos, limitações e riscos restantes

    - Rotas e formatos gerais foram exercitados; a remoção de `password`/hash é mudança intencional de segurança.
    - A aplicação agora exige `SECRET_KEY`; o README documenta configuração PowerShell. O seed só apaga registros com `--reset`, cujo uso fica restrito a banco descartável.
    - A política de autorização segue pendente; não afirmar que endpoints estão protegidos. Testes de 401/403 para recursos e operações autorizadas aguardam definição dos papéis e da propriedade.
    - Cobertura de validação ainda é parcial; outros payloads/campos precisam de schemas e testes específicos.
    - O baseline não incluiu dados preexistentes; migrations ou bancos de usuários reais não foram executados.
    - Nenhum teste SMTP foi executado porque não há integração de notificação conectada aos handlers.

    **Commit da refatoração:** `852a2b42aeedeede822eaabe355d0e9bdac45bfe` — `refactor(task-manager): secure credentials and isolate task queries`.

    **Commit documental deste relatório:** registrado separadamente para evitar referência circular ao hash do próprio relatório; os dados completos constam no resultado final. Nenhuma operação remota foi realizada.
