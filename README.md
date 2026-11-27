# Criação de Skills — Refatoração Arquitetural Automatizada

## Análise Manual

## Projeto 1 — code-smells-project (Python/Flask)

### 1. Identificação do projeto

| Item                | Informação                                                                                            |
| ------------------- | ----------------------------------------------------------------------------------------------------- |
| Linguagem           | Python                                                                                                |
| Framework           | Flask 3.1.1                                                                                           |
| Banco de dados      | SQLite                                                                                                |
| Dependências        | `flask==3.1.1`; `flask-cors==5.0.1`                                                                   |
| Domínio             | API de e-commerce, com produtos, pedidos e usuários                                                   |
| Arquivos analisados | `app.py`, `controllers.py`, `database.py` e `models.py`                                               |
| Arquitetura atual   | Monolítica, com responsabilidades concentradas em quatro arquivos e sem separação adequada de camadas |

### 2. Análise dos problemas encontrados

#### CRITICAL

**Achado 1 — Execução arbitrária de SQL**

- Arquivo e linhas: `app.py:59-78`.
- Evidência: A API executa diretamente uma instrução SQL recebida do cliente.
- Problema: A aplicação permite a execução de SQL fornecido externamente.
- Impacto: Dados podem ser consultados ou alterados sem controle adequado.
- Recomendação: Remover a execução arbitrária, restringir as operações ao domínio e aplicar autenticação e autorização adequadas.

**Achado 2 — Segredos expostos e armazenamento inseguro de senhas**

- Arquivo e linhas: `app.py:7-8`; `controllers.py:276-290`; `database.py:75-82`.
- Evidência: Há chave secreta fixa, debug habilitado, endpoint de saúde expondo chave secreta, caminho do banco e estado de debug, além de senhas armazenadas em texto puro.
- Problema: Informações sensíveis são mantidas ou divulgadas de forma insegura.
- Impacto: A exposição pode facilitar comprometimento da aplicação e das credenciais dos usuários.
- Recomendação: Externalizar segredos, desabilitar debug em produção, restringir o endpoint de saúde e armazenar senhas com hash seguro.

**Achado 3 — SQL Injection**

- Arquivo e linhas: `models.py:43-52`.
- Evidência: Valores recebidos do usuário são concatenados diretamente em consultas SQL; o mesmo padrão aparece em outras funções de manipulação e busca.
- Problema: A construção das consultas permite que a entrada controle partes do SQL.
- Impacto: Um atacante pode acessar ou modificar dados indevidamente.
- Recomendação: Usar consultas parametrizadas e centralizar o acesso ao banco em repositórios seguros.

#### HIGH

**Achado 4 — Controllers com excesso de responsabilidades**

- Arquivo e linhas: `controllers.py:188-220`.
- Evidência: O controller mistura HTTP, validação, regras de negócio e notificações.
- Problema: A implementação viola responsabilidade única e concentra decisões de camadas diferentes.
- Impacto: A manutenção e os testes ficam mais difíceis, e mudanças têm maior risco de regressão.
- Recomendação: Delegar regras de negócio a services, validação a schemas e notificações a um componente próprio.

**Achado 5 — Models com responsabilidades misturadas**

- Arquivo e linhas: `models.py:133-169`.
- Evidência: A função combina persistência, validação de estoque, cálculo de valores, criação de pedidos e montagem de respostas.
- Problema: O model acumula responsabilidades de domínio, persistência e apresentação.
- Impacto: O código fica fortemente acoplado e difícil de testar em isolamento.
- Recomendação: Separar entidades, repositórios, services e serialização de respostas.

#### MEDIUM

**Achado 6 — Risco de inconsistência em transações e concorrência**

- Arquivo e linhas: `models.py:139-168`.
- Evidência: A verificação e a atualização de estoque não são protegidas adequadamente contra concorrência.
- Problema: Operações relacionadas podem ocorrer sem proteção transacional suficiente.
- Impacto: Requisições simultâneas podem produzir estoque ou pedidos inconsistentes.
- Recomendação: Usar transações e mecanismos de controle de concorrência apropriados.

**Achado 7 — Consultas N+1 e duplicação de código**

- Arquivo e linhas: `models.py:171-233`.
- Evidência: Consultas adicionais são realizadas dentro de loops e há duplicação na montagem de pedidos.
- Problema: O fluxo repete acesso ao banco e lógica de construção de dados.
- Impacto: Há degradação de desempenho e maior custo de manutenção.
- Recomendação: Reestruturar as consultas para carregar os dados necessários em conjunto e extrair a lógica compartilhada.

**Achado 8 — Validação inconsistente**

- Arquivo e linhas: `controllers.py:24-58` e `controllers.py:64-93`.
- Evidência: As validações aplicadas na criação não são reproduzidas adequadamente na atualização.
- Problema: Operações equivalentes aceitam conjuntos diferentes de entradas válidas.
- Impacto: Dados inválidos podem entrar no sistema durante atualizações.
- Recomendação: Centralizar e reutilizar os mesmos schemas e regras de validação.

#### LOW

**Achado 9 — Números mágicos**

- Arquivo e linhas: `models.py:256-262`.
- Evidência: Valores e percentuais são usados sem constantes ou nomes explicativos.
- Problema: O significado das regras numéricas não fica claro no código.
- Impacto: Alterações e revisões ficam mais sujeitas a erro.
- Recomendação: Substituir os valores por constantes nomeadas ou configurações explícitas.

**Achado 10 — Nomenclatura e importação desnecessária**

- Arquivo e linhas: `models.py:1-2` e `models.py:24-28`.
- Evidência: Há importação não utilizada e nomes genéricos.
- Problema: A organização e a intenção do código ficam menos legíveis.
- Impacto: A compreensão e a manutenção do módulo são prejudicadas.
- Recomendação: Remover importações não utilizadas e adotar nomes que expressem a responsabilidade de cada elemento.

### 3. Resumo quantitativo

| Severidade | Quantidade |
| ---------- | ---------: |
| CRITICAL   |          3 |
| HIGH       |          2 |
| MEDIUM     |          3 |
| LOW        |          2 |
| **TOTAL**  |     **10** |

### 4. APIs deprecated e dependências obsoletas

Não foi identificada API deprecated com evidência suficiente na análise do projeto. Não foi registrado achado de dependência obsoleta.

### 5. Arquitetura MVC recomendada

- **Models:** entidades e estruturas de domínio de produtos, pedidos e usuários.
- **Views/Routes:** definição dos endpoints Flask e serialização das respostas HTTP.
- **Controllers:** coordenação das requisições e delegação para os services.
- **Services:** regras de negócio, validações de fluxo, estoque, cálculo de valores e notificações.
- **Repositories:** consultas parametrizadas, persistência e transações SQLite.
- **Config:** configurações, segredos e seleção dos ambientes.
- **Middlewares:** CORS, autenticação, autorização e tratamento de requisições.
- **Tratamento centralizado de erros:** conversão consistente de exceções em respostas HTTP, sem expor dados sensíveis.

### 6. Observações da análise

- Os achados foram conferidos novamente no código original.
- Nenhum arquivo do projeto foi modificado durante a análise.
- O risco de concorrência é comprovável pela leitura do código, mas ainda não foi reproduzido por teste simultâneo.
- O resultado sobre APIs deprecated é limitado à evidência disponível nos arquivos analisados; não foi identificada API deprecated com evidência suficiente.

## Projeto 2 — ecommerce-api-legacy (Node.js/Express)

### 1. Identificação do projeto

| Item                | Informação                                                                                           |
| ------------------- | ---------------------------------------------------------------------------------------------------- |
| Linguagem           | JavaScript/Node.js                                                                                   |
| Framework           | Express                                                                                              |
| Banco de dados      | SQLite em memória                                                                                    |
| Dependências        | `express` e `sqlite3`                                                                                |
| Domínio             | LMS/e-commerce de cursos, com usuários, matrículas, pagamentos e relatórios financeiros              |
| Arquivos analisados | `app.js`, `AppManager.js`, `utils.js`, `package.json`, `package-lock.json`, `api.http` e `README.md` |
| Arquitetura atual   | Monolítica, com responsabilidades concentradas principalmente em `AppManager.js`                     |

### 2. Análise dos problemas encontrados

#### CRITICAL

**Achado 1 — Rotas administrativas sem autenticação e autorização**

- Arquivo e linhas: `AppManager.js:80-81` e `AppManager.js:131-137`.
- Evidência: Relatórios financeiros e exclusão de usuários podem ser acessados sem proteção adequada.
- Problema: Rotas administrativas não impõem autenticação e autorização suficientes.
- Impacto: Usuários não autorizados podem consultar informações financeiras ou excluir usuários.
- Recomendação: Adicionar middlewares de autenticação e autorização específicos para as operações administrativas.

**Achado 2 — Cartão exposto em logs e credenciais hardcoded**

- Arquivo e linhas: `AppManager.js:45` e `utils.js:1-6`.
- Evidência: O número completo do cartão é registrado nos logs e existem credenciais sensíveis diretamente no código.
- Problema: Dados de pagamento e credenciais são tratados de forma insegura.
- Impacto: Logs ou código expostos podem permitir uso indevido dessas informações.
- Recomendação: Remover dados completos de cartão dos logs e externalizar credenciais para configuração segura.

#### HIGH

**Achado 3 — Usuários existentes não são autenticados no checkout**

- Arquivo e linhas: `AppManager.js:40-46` e `AppManager.js:73-74`.
- Evidência: O sistema localiza o usuário pelo e-mail, mas não compara a senha informada.
- Problema: A identificação do usuário não comprova a posse da credencial.
- Impacto: O checkout pode ser executado em nome de outro usuário.
- Recomendação: Autenticar o usuário antes do checkout e aplicar autorização ao fluxo de matrícula e pagamento.

**Achado 4 — `AppManager` concentra responsabilidades**

- Arquivo e linhas: `AppManager.js:4-25` e `AppManager.js:28-137`.
- Evidência: A mesma classe mistura banco, SQL, rotas, checkout, pagamentos, relatórios e exclusão de usuários.
- Problema: A classe viola a separação de responsabilidades e concentra múltiplas camadas.
- Impacto: O acoplamento dificulta testes, manutenção e evolução da aplicação.
- Recomendação: Separar rotas, controllers, services, repositories e models por responsabilidade.

**Achado 5 — Armazenamento inseguro de senhas**

- Arquivo e linhas: `utils.js:17-23` e `AppManager.js:18`.
- Evidência: Base64 é usada para representar senhas e existe também senha inicial em texto puro.
- Problema: Base64 é apenas codificação e não oferece hash seguro.
- Impacto: As senhas podem ser recuperadas caso o armazenamento seja exposto.
- Recomendação: Usar algoritmo de hash apropriado para senhas e remover credenciais iniciais em texto puro.

#### MEDIUM

**Achado 6 — Checkout sem transação**

- Arquivo e linhas: `AppManager.js:50-63`.
- Evidência: Matrícula, pagamento e auditoria são operações independentes.
- Problema: O fluxo não garante atomicidade entre as operações relacionadas.
- Impacto: Uma falha intermediária pode deixar dados inconsistentes.
- Recomendação: Encapsular as operações do checkout em uma transação e tratar rollback.

**Achado 7 — Validação insuficiente de entradas**

- Arquivo e linhas: `AppManager.js:28-35`.
- Evidência: Faltam validações de senha obrigatória, e-mail, identificadores, cartão e tamanho do corpo JSON.
- Problema: Entradas inválidas ou excessivas podem chegar à lógica da aplicação.
- Impacto: A aplicação fica sujeita a falhas de integridade e comportamento inesperado.
- Recomendação: Aplicar schemas de validação nos endpoints e limitar o corpo das requisições.

**Achado 8 — Consultas N+1 no relatório**

- Arquivo e linhas: `AppManager.js:89-106`.
- Evidência: Consultas repetidas são realizadas dentro de loops.
- Problema: O relatório aumenta o número de acessos ao banco conforme a quantidade de registros.
- Impacto: O desempenho se degrada com o crescimento dos dados.
- Recomendação: Reestruturar as consultas para buscar os dados relacionados de forma agregada.

**Achado 9 — Tratamento incompleto de erros**

- Arquivo e linhas: `AppManager.js:104-106` e `AppManager.js:131-135`.
- Evidência: Erros de banco são ignorados e podem produzir respostas de sucesso incorretas.
- Problema: Falhas internas não são propagadas nem convertidas em respostas apropriadas.
- Impacto: Clientes podem receber confirmação de operações que falharam e o diagnóstico fica prejudicado.
- Recomendação: Propagar erros para um middleware centralizado e retornar códigos HTTP coerentes.

#### LOW

**Achado 10 — Cache global e configuração acoplada**

- Arquivo e linhas: `utils.js:1-14`.
- Evidência: Há estado global mutável, configuração misturada e variável não utilizada.
- Problema: Configuração e estado compartilhado ficam acoplados ao módulo utilitário.
- Impacto: O comportamento pode variar entre requisições e os testes ficam mais difíceis.
- Recomendação: Isolar configuração, evitar estado global mutável e remover variáveis sem uso.

**Achado 11 — Nomenclatura abreviada e valores mágicos**

- Arquivo e linhas: `AppManager.js:29-33`, `AppManager.js:45-46` e `api.http:7-12`.
- Evidência: Há nomes pouco expressivos e valores fixos sem significado documentado.
- Problema: A intenção dos dados e das regras não é clara para quem mantém o código.
- Impacto: A leitura, a manutenção e a alteração dos fluxos ficam mais sujeitas a erro.
- Recomendação: Usar nomes descritivos e substituir valores fixos por constantes ou configuração nomeada.

### 3. Resumo quantitativo

| Severidade | Quantidade |
| ---------- | ---------: |
| CRITICAL   |          2 |
| HIGH       |          3 |
| MEDIUM     |          4 |
| LOW        |          2 |
| **TOTAL**  |     **11** |

### 4. APIs deprecated e dependências obsoletas

Não foi identificada chamada direta de API deprecated no código da aplicação. Foram identificadas dependências transitivas marcadas como deprecated no `package-lock.json`; isso é diferente do uso direto de uma API obsoleta pelo código da aplicação.

### 5. Arquitetura MVC recomendada

- **Models:** entidades de usuários, cursos, matrículas e pagamentos.
- **Views/Routes:** definição dos endpoints Express, parsing das requisições e serialização das respostas.
- **Controllers:** coordenação das requisições HTTP e delegação para os services.
- **Services:** checkout, matrícula, pagamentos, relatórios e demais regras de negócio.
- **Repositories:** persistência, consultas SQL e transações SQLite.
- **Config:** configurações e variáveis de ambiente, incluindo credenciais externas.
- **Middlewares:** autenticação, autorização, validação, limite de corpo e logging sem dados sensíveis.
- **Tratamento centralizado de erros:** captura de falhas dos controllers e repositories, com respostas HTTP consistentes.

Essa separação reduz o acoplamento: Controllers deixam de conhecer detalhes do banco, Services concentram as regras de negócio e Repositories isolam o SQL. Cada camada pode ser testada separadamente.

### 6. Observações da análise

- Os achados foram conferidos no código e nos arquivos de configuração analisados.
- Nenhum arquivo do projeto foi modificado durante as análises.
- A chave `pk_live` não deve ser classificada automaticamente como segredo privado sem documentação do gateway.
- A senha do banco presente no código é uma informação sensível.
- A existência de dependências transitivas deprecated foi observada no `package-lock.json`, mas não foi identificada chamada direta de API deprecated.
- Os riscos de autenticação, autorização, transação e tratamento de erros exigem testes adicionais para comprovar o comportamento em execução.

## Projeto 3 — task-manager-api (Python/Flask)

### 1. Identificação do projeto

| Item                | Informação                                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| Linguagem           | Python                                                                                                        |
| Framework           | Flask 3.0.0                                                                                                   |
| ORM/banco           | Flask-SQLAlchemy 3.1.1 com SQLite                                                                             |
| Dependências        | Flask, Flask-SQLAlchemy, Flask-CORS, Marshmallow, Requests e python-dotenv                                    |
| Domínio             | Gerenciamento de tarefas, usuários, categorias, autenticação e relatórios                                     |
| Arquivos analisados | 17 arquivos, sendo 15 arquivos Python                                                                         |
| Arquitetura atual   | Parcialmente organizada em `models/`, `routes/`, `services/` e `utils/`, mas com responsabilidades misturadas |

### 2. Análise dos problemas encontrados

#### CRITICAL

**TM-001 — Senhas expostas e protegidas com MD5**

- Arquivos e linhas: `models/user.py:21`, `models/user.py:29`, `models/user.py:32`; `routes/user_routes.py:81`, `routes/user_routes.py:130` e `routes/user_routes.py:210`.
- Evidência: `to_dict()` inclui `'password': self.password`; `set_password()` armazena `hashlib.md5(pwd.encode()).hexdigest()`; `check_password()` compara usando MD5; o login retorna `user.to_dict()`.
- Problema: O hash da senha é exposto nas respostas HTTP e o armazenamento utiliza MD5, que não é apropriado para senhas.
- Impacto: Exposição dos hashes permite ataques offline, e as respostas de criação, atualização e login divulgam material sensível.
- Recomendação: Remover a senha de toda serialização HTTP e migrar para Argon2id, bcrypt ou PBKDF2 com salt e custo adequado.

#### HIGH

**TM-002 — Segredos hardcoded**

- Arquivos e linhas: `app.py:13`; `services/notification_service.py:7-10` e `services/notification_service.py:17`.
- Evidência: `SECRET_KEY` é definida como `'super-secret-key-123'`; o serviço contém `smtp.gmail.com`, porta `587`, usuário `taskmanager@gmail.com` e senha `'senha123'`, utilizados em `server.login(...)`.
- Problema: Segredos e credenciais externas estão diretamente no código-fonte.
- Impacto: Um repositório ou artefato exposto pode permitir comprometimento da aplicação ou da conta SMTP.
- Recomendação: Externalizar os valores para variáveis de ambiente ou gerenciador de segredos e rotacionar credenciais comprometidas.
- Ressalva: Não foi possível confirmar se as credenciais SMTP são reais; o hardcode, porém, está comprovado.

**TM-003 — Token fictício e ausência de autenticação/autorização**

- Arquivos e linhas: `routes/user_routes.py:210`; `routes/task_routes.py:85`, `routes/task_routes.py:156-159` e `routes/task_routes.py:225`; `routes/user_routes.py:42`, `routes/user_routes.py:92` e `routes/user_routes.py:134`.
- Evidência: O login retorna `'fake-jwt-token-' + str(user.id)`, sem assinatura, expiração ou validação. Os endpoints de criação, atualização e exclusão não verificam usuário autenticado, proprietário do recurso ou papel administrativo.
- Problema: O token é previsível e não existe mecanismo efetivo de autenticação ou autorização para os endpoints protegidos.
- Impacto: Clientes não autenticados podem criar, alterar e excluir tarefas e usuários, inclusive alterar dados sensíveis de usuários.
- Recomendação: Implementar autenticação real com sessão segura ou JWT assinado, middleware de autenticação e autorização por recurso e papel.

**TM-004 — Debug habilitado e aplicação exposta em todas as interfaces**

- Arquivo e linha: `app.py:34`.
- Evidência: `app.run(debug=True, host='0.0.0.0', port=5000)`.
- Problema: O modo debug está habilitado e o servidor escuta em todas as interfaces de rede.
- Impacto: Em produção ou em uma rede acessível, podem ser expostos detalhes internos e o debugger do Flask.
- Recomendação: Desabilitar debug fora do desenvolvimento, configurar o ambiente explicitamente e usar um servidor WSGI apropriado.
- Ressalva: A severidade é HIGH em produção; o impacto depende da exposição efetiva. Em ambiente exclusivamente local, classificar como MEDIUM.

#### MEDIUM

**TM-005 — Consultas N+1 na listagem de tarefas**

- Arquivo e linhas: `routes/task_routes.py:14`, `routes/task_routes.py:42` e `routes/task_routes.py:51`.
- Evidência: `Task.query.all()` carrega as tarefas e, dentro do loop, `User.query.get(t.user_id)` e `Category.query.get(t.category_id)` executam consultas adicionais.
- Problema: A quantidade de consultas cresce com a quantidade de tarefas.
- Impacto: Latência e carga no banco aumentam em listas maiores, agravadas pela ausência de paginação.
- Recomendação: Usar `JOIN` ou `joinedload`, reutilizar relacionamentos ORM e adicionar paginação.

**TM-006 — Relatórios com carregamento completo e consultas repetitivas**

- Arquivo e linhas: `routes/report_routes.py:19-30` e `routes/report_routes.py:53-56`.
- Evidência: O relatório executa várias contagens separadas, carrega todas as tarefas com `Task.query.all()`, carrega todos os usuários com `User.query.all()` e executa `Task.query.filter_by(user_id=u.id).all()` para cada usuário.
- Problema: Dados completos são carregados em memória e consultas repetitivas são executadas em loops.
- Impacto: O consumo de memória e o tempo de resposta crescem com o volume de dados.
- Recomendação: Usar agregações SQL, `GROUP BY` e `COUNT`, além de evitar carregar entidades completas quando somente contagens são necessárias.

#### LOW

**TM-007 — Uso de API legada `Query.get()`**

- Arquivos e linhas: `routes/task_routes.py:42`, `routes/task_routes.py:67` e `routes/task_routes.py:158`; `routes/user_routes.py:29` e `routes/user_routes.py:94`.
- Evidência: O código usa `User.query.get(...)` e `Task.query.get(...)`.
- Problema: `Query.get()` é uma API legada no padrão atual do SQLAlchemy 2.x.
- Impacto: Warnings de compatibilidade e maior custo de migração futura.
- Recomendação: Utilizar `db.session.get(Model, id)`.

**TM-008 — Tratamento genérico de exceções**

- Arquivos e linhas: `routes/task_routes.py:62` e `routes/task_routes.py:236`; `routes/user_routes.py:130` e `routes/user_routes.py:149`; `routes/report_routes.py:186`.
- Evidência: Existem blocos `except:` sem tipo que retornam mensagens genéricas.
- Problema: Qualquer exceção é capturada e a causa real não é registrada de forma adequada.
- Impacto: Erros de programação podem ser ocultados e o diagnóstico fica prejudicado.
- Recomendação: Capturar exceções específicas, registrar logs estruturados e centralizar o tratamento de erros HTTP.

### 3. Achados complementares

Os achados abaixo são reais, mas ficam separados dos oito principais para não misturar problemas arquiteturais e de qualidade com os achados prioritários de segurança, performance e compatibilidade.

**TM-009 — Rotas concentram responsabilidades excessivas**

- Severidade: MEDIUM.
- Referências: `routes/task_routes.py:85-152`, `routes/task_routes.py:156-220` e `routes/user_routes.py:42-89`.
- Evidência: As rotas misturam parsing HTTP, validação, regras de negócio, consultas, transações e serialização.
- Impacto: Maior acoplamento, dificuldade de teste e risco de regressões.
- Recomendação: Delegar regras a services, validação a schemas e persistência a repositories.

**TM-010 — Duplicação de código**

- Severidade: LOW.
- Referências: `routes/task_routes.py:27-38`, `routes/task_routes.py:69-78`, `routes/user_routes.py:165-179` e `routes/report_routes.py:32-43`.
- Evidência: O cálculo de tarefas atrasadas aparece repetido; validações de tarefas também são repetidas entre criação e atualização.
- Impacto: Correções podem ser aplicadas em um fluxo e esquecidas em outro.
- Recomendação: Extrair regras compartilhadas para services ou funções de domínio testáveis.

**TM-011 — Models acumulam responsabilidades**

- Severidade: LOW.
- Referências: `models/user.py:17-36` e `models/task.py:26-67`.
- Evidência: Os models combinam persistência ORM, serialização, hashing/verificação de senha e validações de domínio.
- Impacto: A separação entre entidade, segurança e representação HTTP fica prejudicada.
- Recomendação: Manter entidades e relacionamentos nos models e mover schemas, autenticação e serialização para componentes próprios.

**TM-012 — Serviço de notificações mistura responsabilidades**

- Severidade: LOW.
- Referências: `services/notification_service.py:4-10`, `services/notification_service.py:12-24` e `services/notification_service.py:27-42`.
- Evidência: O serviço configura SMTP, envia e-mail e mantém notificações em uma lista em memória.
- Impacto: O estado é perdido no reinício e responsabilidades externas ficam acopladas ao armazenamento temporário.
- Recomendação: Separar configuração, transporte de e-mail e persistência ou fila de notificações.

**TM-013 — Constantes centralizadas não utilizadas**

- Severidade: LOW.
- Referências: `utils/helpers.py`; `routes/task_routes.py:109`; `routes/user_routes.py:72`.
- Evidência: `utils/helpers.py` define constantes para status, papéis, limites e prioridade, mas as rotas repetem os valores diretamente.
- Impacto: Alterações podem produzir validações inconsistentes.
- Recomendação: Centralizar as regras e reutilizar as constantes ou schemas.

**TM-014 — Dependências declaradas sem uso evidente**

- Severidade: LOW.
- Dependências: `marshmallow`, `requests` e `python-dotenv`.
- Evidência: Não há uso evidente dessas dependências nos arquivos analisados.
- Impacto: Aumentam a superfície de manutenção e podem gerar confusão sobre as capacidades realmente utilizadas.
- Recomendação: Confirmar o uso em toda a aplicação e remover dependências não utilizadas.
- Ressalva: Achado parcialmente confirmado; a análise estática dos arquivos presentes não comprova ausência de uso externo.

### 4. Resumo quantitativo

#### Achados principais

| Severidade | Quantidade |
| ---------- | ---------: |
| CRITICAL   |          1 |
| HIGH       |          3 |
| MEDIUM     |          2 |
| LOW        |          2 |
| **TOTAL**  |      **8** |

#### Achados complementares

6 achados adicionais:

- 1 MEDIUM.
- 5 LOW.

### 5. Limitações e riscos não comprovados

- **SQL Injection:** não confirmado; as consultas analisadas usam SQLAlchemy e não foi encontrada construção de SQL bruto com entrada do usuário.
- **Brute force:** risco plausível no login, mas exige testes adicionais de taxa e comportamento.
- **CORS excessivamente permissivo:** `CORS(app)` existe, mas o impacto depende da configuração efetiva e do ambiente.
- **Integridade referencial na exclusão de categorias:** exige testes e confirmação da configuração de foreign keys do SQLite.
- **Dependências transitivas vulneráveis:** não foram auditadas.
- **Debug:** o risco é condicionado ao ambiente de execução e à exposição efetiva da aplicação.

### 6. APIs deprecated e dependências obsoletas

- Foi identificado uso direto de `Model.query.get()`, API legada do SQLAlchemy 2.x; a recomendação é `db.session.get(Model, id)`.
- `datetime.utcnow()` aparece em vários módulos e merece revisão para compatibilidade com versões recentes do Python. Não foi classificado automaticamente como API deprecated sem verificar a versão e a documentação aplicáveis.
- Não foram auditadas dependências transitivas quanto a vulnerabilidades ou obsolescência.

### 7. Arquitetura MVC recomendada

- **Models:** entidades e relacionamentos ORM de usuários, tarefas e categorias.
- **Views/Routes:** endpoints HTTP, parsing das requisições e serialização das respostas.
- **Controllers:** coordenação das requisições e delegação para os services.
- **Services:** regras de negócio, autenticação, autorização, tarefas, usuários e relatórios.
- **Repositories:** consultas, agregações e persistência SQLAlchemy.
- **Schemas:** validação e serialização com Marshmallow.
- **Config:** configurações por ambiente e segredos externos ao código.
- **Middlewares:** autenticação, autorização, CORS e tratamento centralizado de erros.
- **Tests:** validação dos endpoints, regras de negócio, segurança e relatórios.

Essa organização aproveita as pastas já existentes: `models/` continua responsável pelas entidades, `routes/` permanece como camada HTTP, `services/` recebe as regras de negócio e `utils/` pode concentrar helpers realmente compartilhados. Repositories, schemas, configuração e middlewares devem ser adicionados somente onde removem responsabilidades das rotas e melhoram a testabilidade, sem criar camadas artificiais.

### 8. Observações da análise

- Os oito achados principais foram conferidos novamente no código original.
- Os achados complementares são problemas reais de arquitetura ou qualidade, mas não devem ser somados aos oito principais.
- As ressalvas sobre credenciais SMTP, debug, CORS, brute force, integridade referencial e dependências transitivas foram preservadas.
- Nenhum arquivo do projeto foi modificado durante a análise manual.

## Construção da Skill `refactor-arch`

### Objetivo e decisões de design

A Skill `refactor-arch` foi desenvolvida para apoiar a **análise, a auditoria e a refatoração incremental** de aplicações backend legadas, tomando a arquitetura Model-View-Controller (MVC) como referência para a organização das responsabilidades.

O fluxo foi dividido em três fases sequenciais:

1. **Análise do projeto:** identificação da linguagem, framework, dependências, banco de dados, organização dos arquivos, endpoints e fluxos relevantes.
2. **Auditoria arquitetural:** identificação e classificação de problemas com base em evidências do código, elaboração do relatório e proposta de plano de refatoração.
3. **Refatoração e validação:** execução das alterações aprovadas, verificação dos comportamentos afetados, documentação de limitações e commit Git local seguro após validação bem-sucedida.

A passagem da segunda para a terceira fase exige **aprovação humana explícita**. As duas primeiras fases não alteram o código da aplicação; a auditoria pode produzir seu relatório Markdown. Essa decisão evita modificações prematuras e mantém a pessoa responsável no controle das intervenções.

Outras decisões centrais foram preservar os contratos legítimos dos endpoints, priorizar problemas de maior impacto, evitar reescritas desnecessárias e registrar separadamente os findings resolvidos, parcialmente resolvidos, adiados ou não verificados.

### Estrutura do `SKILL.md` e dos arquivos de referência

A implementação foi distribuída entre um arquivo principal e cinco documentos especializados:

| Arquivo                    | Responsabilidade                                                                                                     |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `SKILL.md`                 | Orquestrar as fases, estabelecer regras obrigatórias, exigir aprovação, definir validações e critérios de conclusão. |
| `project-analysis.md`      | Orientar o levantamento da stack, da arquitetura existente e dos fluxos da aplicação.                                |
| `anti-pattern-catalog.md`  | Apoiar a identificação e a classificação de problemas arquiteturais, de segurança e de qualidade.                    |
| `audit-report-template.md` | Padronizar evidências, severidades, recomendações e plano de refatoração nos relatórios.                             |
| `mvc-guidelines.md`        | Definir as responsabilidades das camadas e as fronteiras entre rotas, controllers, services, repositories e models.  |
| `refactoring-playbook.md`  | Descrever transformações, verificações, testes de regressão e condições para o commit local.                         |

Essa divisão evita concentrar todas as instruções em um único documento. A Skill utiliza **carregamento progressivo de referências**: na Fase 1 consulta `project-analysis.md`; na Fase 2, `anti-pattern-catalog.md` e `audit-report-template.md`; e na Fase 3, `mvc-guidelines.md` e `refactoring-playbook.md`.

A estratégia também contribui para reduzir leituras repetitivas e o consumo de contexto do agente.

### Seleção dos anti-patterns

O catálogo reúne categorias de problemas recorrentes em aplicações backend legadas. Sua seleção contempla as dimensões de segurança, separação de responsabilidades, persistência, desempenho, validação e manutenção.

Entre os problemas contemplados estão:

- **Segurança:** execução arbitrária de SQL, SQL injection, segredos no código, armazenamento inadequado de senhas e falhas de autenticação ou autorização.
- **Arquitetura:** God Class/God Module, Fat Controller, regras de negócio em rotas e acoplamento entre camadas.
- **Persistência e desempenho:** transações inseguras, problemas de concorrência, consultas N+1 e uso inadequado de conexões ou estado compartilhado.
- **Robustez e manutenção:** validação inconsistente, tratamento inadequado de exceções, duplicação de regras, valores mágicos e APIs obsoletas.

A escolha desses grupos está relacionada ao objetivo da Skill: melhorar a arquitetura MVC sem desconsiderar vulnerabilidades e defeitos funcionais que podem comprometer a aplicação após a reorganização.

A auditoria exige **evidência observável**, localização precisa e explicação do impacto de cada finding. Também orienta a consolidação de manifestações de uma mesma causa-raiz, evitando duplicações artificiais para atingir uma quantidade mínima.

### Agnosticidade tecnológica

A Skill foi projetada para funcionar em diferentes linguagens e frameworks, sem pressupor uma estrutura de diretórios ou biblioteca específica.

A **Fase 1 identifica a stack real** antes de selecionar estratégias de implementação. As regras arquiteturais são expressas por responsabilidades, e não por nomes obrigatórios de arquivos: rotas tratam o vínculo HTTP; controllers coordenam requisições; services concentram regras de negócio; repositories encapsulam a persistência; e models representam dados de domínio.

Os exemplos do playbook incluem tecnologias distintas, como Python/Flask e Node.js/Express, mas são **ilustrativos**. O agente deve adaptá-los às bibliotecas e versões efetivamente encontradas, sem copiar padrões incompatíveis.

A capacidade de generalização foi avaliada nos três projetos do experimento: **Python/Flask**, **Node.js/Express** e **Python/Flask**.

### Desafios encontrados e soluções adotadas

A construção foi iterativa, especialmente durante a aplicação ao Projeto 1, desenvolvido em Python/Flask com SQLite.

#### Separação MVC incompleta

Uma execução inicial melhorou a segurança e modularizou arquivos, mas ainda permitia que controllers acessassem a persistência diretamente e que regras de acesso a dados permanecessem em camadas inadequadas. As instruções foram reforçadas para exigir responsabilidades explícitas, verificação de imports e chamadas reais, além de critérios de aceite para a arquitetura resultante.

#### Validação insuficiente

Relatórios de execução, isoladamente, não demonstravam que os fluxos continuavam funcionais. A Skill passou a exigir inicialização da aplicação, verificações de endpoints, testes de cenários autorizados e rejeitados e, quando aplicável, **testes de regressão reproduzíveis** com configuração, dados isolados e comandos documentados.

#### Compatibilidade com credenciais legadas

A correção do armazenamento inseguro de senhas precisava considerar usuários existentes. No Projeto 1, adotou-se rehash após login válido, sem bloquear silenciosamente credenciais legadas. A migração completa ou uma política de redefinição de senhas permaneceu documentada como limitação.

#### Proteção de operações destrutivas

A revisão identificou que a operação administrativa de reset do banco precisava de controles adicionais. A implementação passou a exigir habilitação explícita em desenvolvimento ou teste e a bloquear a funcionalidade em produção.

#### Persistência das alterações no Git

Inicialmente, a Skill concluía a refatoração sem gerar um commit. O fluxo foi atualizado para criar **um commit local seguro após validação bem-sucedida**, inspecionando os arquivos incluídos e excluindo segredos, bancos de dados, artefatos gerados e alterações não relacionadas. O `push` automático permanece proibido.

#### Controle de escopo e consumo de contexto

Foram incluídas instruções para leituras direcionadas, reutilização das evidências das fases anteriores, alterações pequenas e priorização de problemas relevantes. O objetivo é reduzir trabalho redundante sem sacrificar a verificação técnica.

### Síntese

A `refactor-arch` resultou em um processo de refatoração assistida por IA com **fases delimitadas, aprovação humana, rastreabilidade dos findings, testes e controle de alterações**.

A experiência com o primeiro projeto mostrou que instruções genéricas, como “melhorar a arquitetura”, precisam ser acompanhadas de critérios verificáveis: separação efetiva de camadas, preservação de comportamentos legítimos, validação executada e documentação das limitações. A aplicação aos Projetos 2 e 3 permitiu avaliar a consistência e os limites dessa abordagem. A versão final da skill foi comparada com `diff -rq` e não apresentou diferenças entre os três projetos; o Projeto 1, porém, participou do desenvolvimento iterativo da skill.

---

## Resultados

### C.1. Auditorias por severidade

| Projeto   | Stack                       | CRITICAL |   HIGH | MEDIUM |   LOW |  Total | Relatório                                 |
| --------- | --------------------------- | -------: | -----: | -----: | ----: | -----: | ----------------------------------------- |
| 1         | Python / Flask / SQLite     |        2 |      4 |      4 |     2 |     12 | [Auditoria 1](reports/audit-project-1.md) |
| 2         | Node.js / Express / SQLite  |        0 |      4 |      4 |     2 |     10 | [Auditoria 2](reports/audit-project-2.md) |
| 3         | Python / Flask / SQLAlchemy |        1 |      2 |      4 |     2 |      9 | [Auditoria 3](reports/audit-project-3.md) |
| **Total** |                             |    **3** | **10** | **12** | **6** | **31** |                                           |

As contagens correspondem às auditorias automatizadas, não à análise manual. Diferenças de agrupamento e severidade não implicam automaticamente falsos positivos ou negativos.

### C.2. Comparação antes/depois

Estruturas de código obtidas com `git ls-tree -r --name-only --full-tree 6d1ce62` (original) e `git ls-tree -r --name-only --full-tree HEAD` (HEAD `9edbaa8`). Foram omitidos README, manifestos de dependências, skill e evidências para destacar a arquitetura.

#### Projeto 1 — code-smells-project

**Antes**

```text
code-smells-project/
├── app.py
├── controllers.py
├── database.py
└── models.py
```

**Depois**

```text
code-smells-project/
├── app.py
├── auth.py
├── controllers.py
├── database.py
├── models.py
├── repositories.py
├── services.py
└── tests/
    └── test_phase3_regressions.py
```

#### Projeto 2 — ecommerce-api-legacy

**Antes**

```text
ecommerce-api-legacy/
└── src/
    ├── AppManager.js
    ├── app.js
    └── utils.js
```

**Depois**

```text
ecommerce-api-legacy/
├── src/
│   ├── app.js
│   ├── config.js
│   ├── controllers/
│   │   └── LmsController.js
│   ├── middlewares.js
│   ├── repositories/
│   │   ├── LmsRepository.js
│   │   └── database.js
│   └── services/
│       └── CheckoutService.js
└── test/
    └── lms.test.js
```

#### Projeto 3 — task-manager-api

**Antes**

```text
task-manager-api/
├── app.py
├── database.py
├── models/
│   ├── __init__.py
│   ├── category.py
│   ├── task.py
│   └── user.py
├── routes/
│   ├── __init__.py
│   ├── report_routes.py
│   ├── task_routes.py
│   └── user_routes.py
├── seed.py
├── services/
│   ├── __init__.py
│   └── notification_service.py
└── utils/
    ├── __init__.py
    └── helpers.py
```

**Depois**

```text
task-manager-api/
├── app.py
├── config.py
├── controllers/
│   └── task_controller.py
├── database.py
├── models/
│   ├── __init__.py
│   ├── category.py
│   ├── task.py
│   └── user.py
├── repositories/
│   ├── report_repository.py
│   └── task_repository.py
├── routes/
│   ├── __init__.py
│   ├── report_routes.py
│   ├── task_routes.py
│   └── user_routes.py
├── seed.py
├── services/
│   ├── __init__.py
│   ├── notification_service.py
│   └── task_service.py
├── tests/
│   └── test_refactor.py
└── utils/
    ├── __init__.py
    └── helpers.py
```

### C.3. Checklist de validação

| Verificação                                            | Projeto 1                                                  | Projeto 2                                                               | Projeto 3                                                               |
| ------------------------------------------------------ | ---------------------------------------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| Linguagem, framework e domínio identificados           | Sim                                                        | Sim                                                                     | Sim                                                                     |
| Contagem de arquivos analisados conferida              | Não verificada independentemente                           | Não verificada independentemente                                        | Não verificada independentemente                                        |
| Relatório conforme template, linhas exatas e ordenação | Relatório existente; conformidade integral não reconferida | Relatório existente; conformidade integral não reconferida              | Relatório existente; conformidade integral não reconferida              |
| Mínimo de cinco findings                               | 12                                                         | 10                                                                      | 9                                                                       |
| APIs legadas/deprecated                                | Não identificadas na análise manual                        | Dependências transitivas deprecated na análise manual                   | `Query.get()` identificado na análise manual                            |
| Pausa para aprovação                                   | Fluxo iterativo; não reconferido integralmente             | Confirmada                                                              | Confirmada                                                              |
| Estrutura MVC e controllers                            | Reorganizada em módulos                                    | Camadas separadas                                                       | Parcial: GET /tasks em camadas; outras rotas misturam responsabilidades |
| Configuração segura                                    | Variáveis de ambiente                                      | `config.js`                                                             | `config.py`                                                             |
| Models e rotas                                         | Módulos existentes reorganizados                           | Rotas em `src/app.js`; dados encapsulados no repository                 | Models ORM e rotas existentes preservados                               |
| Tratamento centralizado de erros                       | Implementado                                               | Implementado                                                            | Implementado; cobertura parcial de entradas                             |
| Entry point                                            | `app.py`                                                   | `src/app.js`                                                            | `app.py`                                                                |
| Build / sintaxe                                        | Compilação aprovada                                        | `npm test` aprovado; build separado não registrado                      | `compileall` retorno 0                                                  |
| Inicialização                                          | Flask iniciado                                             | Porta 3000                                                              | Flask iniciado, SQLite em memória                                       |
| Endpoints                                              | `/health`, `/produtos`; `/admin/query` removido            | Checkout 200; relatório 200                                             | `/health` 200, `/tasks` 200, cadastro 201, login 200 e 401              |
| Segurança                                              | Remoção de SQL arbitrário                                  | 401/403/200 e senha obrigatória 400                                     | Senha/hash ausentes nas respostas; autorização adiada                   |
| Testes automatizados                                   | 9 aprovados                                                | 2 aprovados                                                             | 6 aprovados                                                             |
| Git                                                    | Publicado                                                  | Publicado (`4bb5ad9`)                                                   | Dois commits locais; publicação pendente na coleta                      |
| Limitações documentadas                                | Sim                                                        | Sim                                                                     | Sim                                                                     |
| Status global                                          | `PARCIALMENTE_CONCLUIDA`                                   | `PARCIALMENTE_CONCLUIDA` no relatório geral; correção pontual concluída | `PARCIALMENTE_CONCLUIDA`                                                |

O checklist distingue evidências executadas de itens não reconferidos. A aprovação dos testes não comprova cobertura integral de todos os contratos ou segurança para produção.

### C.4. Resultados e evidências por projeto

### Resultado do Projeto 1 — code-smells-project

A aplicação foi iniciada com sucesso no ambiente local e os nove testes de regressão foram aprovados em 6,921 segundos. A refatoração permaneceu classificada como `PARCIALMENTE_CONCLUIDA` devido às limitações documentadas, e não por falhas observadas nos testes executados.

#### Evidências de execução

As evidências foram coletadas após a refatoração do Projeto 1, em ambiente local Windows, utilizando Python 3.12, ambiente virtual e Git Bash.

#### Inicialização da aplicação Flask

A aplicação foi iniciada com a variável de ambiente `SECRET_KEY` configurada. O servidor Flask iniciou na porta 5000, com o modo de depuração desativado.

**Comandos executados:**

```bash
export SECRET_KEY="chave-local-temporaria-para-validacao"
python app.py
```

**Evidência:**

![Projeto 1 - Inicialização do Flask](docs/evidencias/projeto-1/01-flask-inicializado.png)

#### Verificação do endpoint de saúde

Foi realizada uma requisição HTTP ao endpoint `/health`, que retornou informações de status da aplicação.

**Comando:**

```bash
curl -i http://127.0.0.1:5000/health
```

**Resposta observada:**

```json
{
  "database": "connected",
  "status": "ok",
  "versao": "1.0.0"
}
```

**Evidência:**

![Projeto 1 - Health check](docs/evidencias/projeto-1/02-health.png)

#### Validação da listagem de produtos

O endpoint `/produtos` retornou uma resposta JSON com `sucesso: true` e dez produtos cadastrados, demonstrando o funcionamento da consulta após a reorganização arquitetural.

**Comando:**

```bash
curl -i http://127.0.0.1:5000/produtos
```

**Evidência:**

![Projeto 1 - Listagem de produtos](docs/evidencias/projeto-1/03-produtos.png)

#### Verificação da remoção do endpoint inseguro

O endpoint `/admin/query`, identificado na auditoria como uma vulnerabilidade crítica por permitir execução arbitrária de SQL, deixou de estar disponível após a refatoração.

**Comando:**

```bash
curl -i http://127.0.0.1:5000/admin/query
```

A requisição retornou uma mensagem de rota inexistente, comportamento esperado após a remoção do endpoint. O código HTTP 404 também foi registrado na validação relatada pelo Copilot.

**Evidência:**

![Projeto 1 - Endpoint admin query removido](docs/evidencias/projeto-1/04-admin-query-404.png)

#### Execução dos testes automatizados

Foi executada a suíte de regressão do Projeto 1, abrangendo autenticação, senhas legadas, integridade referencial, proteção de operações administrativas e respostas da aplicação.

**Resultado observado:**

```text
Ran 9 tests in 6.921s
```

Os nove testes individuais apresentaram resultado `ok`.

**Evidência:**

![Projeto 1 - Nove testes de regressão aprovados](docs/evidencias/projeto-1/05-testes-regressao.png)

#### Registro das alterações no GitHub

Após a validação, foram registrados os seguintes commits:

| Hash      | Descrição                                                         |
| --------- | ----------------------------------------------------------------- |
| `a46e861` | `refactor(project-1): complete MVC refactoring`                   |
| `5b59608` | `docs(skill): finalize refactor-arch improvements afterproject 1` |

A saída de `git log` confirmou que as referências `HEAD`, `main` e `origin/main` apontavam para o commit `5b59608`, evidenciando a sincronização da versão local com a referência remota.

#### Limitações identificadas

Apesar dos testes aprovados e da inicialização bem-sucedida, a execução da Fase 3 foi classificada como `PARCIALMENTE_CONCLUIDA`, devido a atividades ainda não integralmente validadas, incluindo a migração de credenciais legadas, a compatibilidade com bancos SQLite preexistentes e verificações adicionais em cenários reais.

Essas limitações foram mantidas documentadas para não apresentar a refatoração como integralmente concluída sem evidências suficientes.

### Resultado do Projeto 2 — ecommerce-api-legacy

A Skill `refactor-arch` foi aplicada à API LMS desenvolvida em Node.js/Express, originalmente organizada de forma monolítica, com concentração de responsabilidades na classe `AppManager`.

A Fase 1 identificou a stack e a arquitetura existente. Na Fase 2, a auditoria automatizada registrou **10 findings**, distribuídos em 0 CRITICAL, 4 HIGH, 4 MEDIUM e 2 LOW, conforme o relatório `reports/audit-project-2.md`. Essa contagem é distinta dos 11 problemas identificados na análise manual.

A Fase 2 foi interrompida para aprovação humana antes das alterações. Após revisão do plano, a Fase 3 reorganizou a aplicação em camadas MVC, incorporando separação entre rotas, controllers, services, repositories e configuração.

#### Comparação arquitetural antes/depois

| Antes da refatoração                                              | Depois da refatoração                                             |
| ----------------------------------------------------------------- | ----------------------------------------------------------------- |
| `AppManager.js` concentrava rotas, SQL, checkout e respostas HTTP | Responsabilidades distribuídas entre camadas                      |
| Regras de negócio acopladas ao tratamento HTTP                    | `CheckoutService.js` concentra o fluxo de checkout                |
| Consultas SQL misturadas à classe principal                       | `LmsRepository.js` encapsula a persistência                       |
| Configurações e credenciais no código                             | Configuração extraída para `config.js`                            |
| Tratamento de erros disperso                                      | Middleware centralizado                                           |
| Ausência de testes automatizados adequados aos fluxos auditados   | `test/lms.test.js` contém testes de checkout e controle de acesso |

A estrutura resultante inclui:

```text
src/
├── app.js
├── config.js
├── controllers/
│   └── LmsController.js
├── services/
│   └── CheckoutService.js
├── repositories/
│   ├── database.js
│   └── LmsRepository.js
└── middlewares.js

test/
└── lms.test.js
```

#### Evidências de execução

Os testes foram realizados localmente em Windows, utilizando Git Bash, Node.js e npm.

**1. Testes automatizados**

Comando executado:

```bash
npm test
```

Resultado observado:

```text
tests 2
pass 2
fail 0
```

![Projeto 2 - Testes automatizados](docs/evidencias/projeto-2/02-testes.png)

**2. Inicialização da aplicação**

Comando executado:

```bash
ADMIN_API_TOKEN=token-admin-teste USER_API_TOKEN=token-usuario-teste npm start
```

Resultado observado:

```text
LMS rodando na porta 3000
```

![Projeto 2 - Inicialização](docs/evidencias/projeto-2/01-inicializacao.png)

**3. Checkout com sucesso**

Foi realizada uma requisição `POST /api/checkout` com dados válidos de usuário, senha, curso e cartão de teste.

Resposta observada:

```text
HTTP/1.1 200 OK
{"msg":"Sucesso","enrollment_id":2}
```

![Projeto 2 - Checkout](docs/evidencias/projeto-2/03-checkout-sucesso.png)

**4. Validação de senha obrigatória**

Uma requisição de checkout sem o campo `pwd` foi rejeitada:

```text
HTTP/1.1 400 Bad Request
Bad Request
```

Esse resultado comprova a rejeição de requisições sem senha, após a remoção do fallback inseguro `123456`.

![Projeto 2 - Senha obrigatória](docs/evidencias/projeto-2/04-checkout-senha-obrigatoria.png)

**5. Autenticação e autorização administrativas**

Foram realizadas três requisições ao endpoint `GET /api/admin/financial-report`:

| Cenário                | HTTP observado   |
| ---------------------- | ---------------- |
| Sem credenciais        | 401 Unauthorized |
| Token de usuário comum | 403 Forbidden    |
| Token administrativo   | 200 OK           |

A resposta administrativa autorizada retornou dados financeiros de cursos e matrículas em formato JSON.

![Projeto 2 - Autenticação](docs/evidencias/projeto-2/05-autenticacao.png)

#### Commits e rastreabilidade

| Commit    | Descrição                                |
| --------- | ---------------------------------------- |
| `a137c1c` | `refactor ecommerce API into MVC layers` |
| `3637d7b` | `fix checkout require password`          |

Os commits foram confirmados localmente na branch `main`. Posteriormente, foram publicados com o commit de documentação `4bb5ad9` (`docs(project-2): add evidence and Copilot skill`).

#### Limitações e status final

A execução geral da refatoração foi classificada como `PARCIALMENTE_CONCLUIDA`.

Embora a aplicação tenha iniciado corretamente e os cenários principais tenham passado nas verificações realizadas, permaneceram limitações documentadas:

- Ausência de teste específico de rollback após falha intermediária.
- Concorrência transacional não validada.
- Migração de senhas legadas não realizada.
- Validações adicionais de entradas não implementadas integralmente.
- Vulnerabilidades de dependências apontadas pelo npm, sem atualização automática fora do escopo aprovado.
- Uso de tokens administrativos estáticos de ambiente, adequado apenas ao contexto experimental adotado.

A correção pontual posterior, que eliminou a senha padrão, foi concluída e validada sem ampliar o escopo da refatoração.

O resultado demonstra a capacidade da Skill de reorganizar uma aplicação Node.js/Express em camadas MVC, aplicar melhorias de segurança e preservar os comportamentos essenciais verificados, mantendo explícitas as limitações remanescentes.

### Resultado do Projeto 3 — task-manager-api

A auditoria automatizada identificou nove findings. Após a pausa obrigatória, a pessoa responsável aprovou a refatoração com adiamento de P3-002, pois a política de papéis e propriedade dos recursos não estava definida.

| Finding | Severidade | Resultado | Alteração ou limitação                                                                     |
| ------- | ---------- | --------- | ------------------------------------------------------------------------------------------ |
| P3-001  | CRITICAL   | Resolvido | Hash adaptativo, remoção da senha da serialização e rehash de MD5 legado após login válido |
| P3-002  | HIGH       | Adiado    | Token fictício e ausência de guards permanecem                                             |
| P3-003  | HIGH       | Parcial   | GET /tasks separado em camadas; outras rotas ainda misturam HTTP, regras e ORM             |
| P3-004  | MEDIUM     | Resolvido | Segredos externalizados; SMTP não validado em execução                                     |
| P3-005  | MEDIUM     | Resolvido | Eager loading e agregações; sem benchmark                                                  |
| P3-006  | MEDIUM     | Parcial   | Validações adicionadas, sem cobertura integral                                             |
| P3-007  | MEDIUM     | Resolvido | Seed não destrutivo por padrão e reset explícito                                           |
| P3-008  | LOW        | Resolvido | Reutilização de `Task.is_overdue()`                                                        |
| P3-009  | LOW        | Resolvido | Imports identificados removidos                                                            |

**Status:** `PARCIALMENTE_CONCLUIDA` — 6 resolvidos, 2 parcialmente resolvidos e 1 adiado, conforme [relatório](reports/audit-project-3.md).

#### Evidências de execução

Ambiente local Windows, Git Bash, Python 3.12.8, SQLite em memória. As dependências foram instaladas com `python -m pip install -r requirements.txt` após uma tentativa inicial de testes falhar por ausência de Flask-SQLAlchemy.

**1. Testes automatizados**

```bash
python -m unittest discover -s tests -v
```

Seis testes aprovados em 1,143 segundos. O relatório registra smoke tests de 22 combinações de método/rota, incluídos na suíte. Foram verificados configuração obrigatória, contratos, rehash legado, entradas inválidas, seed e listagem de tarefas.

![Projeto 3 - Testes](docs/evidencias/projeto-3/01-testes.png)

A compilação também foi aprovada (`echo $?` retornou 0):

```bash
python -m compileall -q app.py config.py database.py seed.py models routes controllers services repositories utils tests
```

**2. Inicialização e health check**

```bash
SECRET_KEY="mba-projeto3-teste-local" DATABASE_URL="sqlite://" PORT=5000 python app.py
curl -i http://127.0.0.1:5000/health
```

O servidor iniciou e `/health` retornou HTTP 200 com `status: ok`.

![Projeto 3 - Inicialização](docs/evidencias/projeto-3/02-inicializacao.png)

**3. Listagem de tarefas**

```bash
curl -i http://127.0.0.1:5000/tasks
```

HTTP 200 com `[]`, esperado para o banco em memória vazio.

![Projeto 3 - Listagem](docs/evidencias/projeto-3/03-listagem-tarefas.png)

**4. Cadastro de usuário**

```bash
curl -i -X POST http://127.0.0.1:5000/users \
  -H 'Content-Type: application/json' \
  -d '{"name":"Usuario Teste","email":"teste@example.com","password":"Teste123456"}'
```

HTTP 201, usuário ID 1, papel `user`, sem senha ou hash na resposta.

![Projeto 3 - Cadastro](docs/evidencias/projeto-3/04-cadastro-usuario.png)

**5. Login válido**

```bash
curl -i -X POST http://127.0.0.1:5000/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"teste@example.com","password":"Teste123456"}'
```

HTTP 200, dados do usuário sem senha/hash. O token `fake-jwt-token-1` confirma a pendência de autenticação verificável.

![Projeto 3 - Login](docs/evidencias/projeto-3/05-login-sucesso.png)

**6. Login inválido**

```bash
curl -i -X POST http://127.0.0.1:5000/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"teste@example.com","password":"SenhaIncorreta"}'
```

HTTP 401, mensagem `Credenciais inválidas`, sem token.

![Projeto 3 - Senha inválida](docs/evidencias/projeto-3/06-login-senha-invalida.png)

#### Commits e limitações

| Commit    | Descrição                                                           |
| --------- | ------------------------------------------------------------------- |
| `852a2b4` | refactor(task-manager): secure credentials and isolate task queries |
| `9edbaa8` | docs(task-manager): record refactoring audit results                |

Os commits estavam locais na coleta. O agente produziu dois commits em vez do único commit previsto no fluxo; o histórico foi preservado. Não houve push automático. A separação MVC e as validações permanecem parciais; não houve benchmark, validação com banco preexistente, teste SMTP real ou baseline de execução anterior à refatoração. O mecanismo temporário de migração de MD5 permanece. A aplicação não deve ser considerada pronta para produção.

### C.5. Comportamento em stacks diferentes

| Dimensão             | Projeto 1                              | Projeto 2                        | Projeto 3                                                                 |
| -------------------- | -------------------------------------- | -------------------------------- | ------------------------------------------------------------------------- |
| Organização inicial  | Monolítica                             | God Class                        | Parcialmente modularizada                                                 |
| Estratégia           | Módulos Python                         | Diretórios por camada            | Aproveitamento de models/routes/services e novos repositories/controllers |
| Persistência         | SQLite direto                          | SQLite direto                    | SQLAlchemy ORM                                                            |
| Segurança priorizada | SQL arbitrário, SQL injection e senhas | Checkout e acesso administrativo | Senhas, configuração e seed                                               |
| Testes aprovados     | 9                                      | 2                                | 6                                                                         |

A skill adaptou a organização à stack sem exigir nomes de arquivos idênticos. No Projeto 1 houve evolução iterativa das instruções; os Projetos 2 e 3 utilizaram a versão consolidada. A comparação `diff -rq` entre as três cópias finais não retornou diferenças. Isso sustenta a reutilização em dois ecossistemas de linguagem e três aplicações, mas não prova generalização universal. O Projeto 3 demonstra que a presença de novas camadas não garante a separação completa de responsabilidades. Não foram medidos consumo de tokens, tempo comparativo ou desempenho antes/depois. Ao todo, 17 testes automatizados foram aprovados nas execuções registradas, com coberturas distintas.

## Como Executar

### D.1. Pré-requisitos

- Git, VS Code e GitHub Copilot com acesso ao modo Agent e suporte a Agent Skills habilitado.
- Python 3.12 (Projetos 1 e 3), ambiente virtual e pip; Node.js 20 e npm (Projeto 2).
- Cópia local do repositório. Para repetir o experimento, utilize uma cópia descartável do estado original e disponibilize a skill final em `.github/skills/refactor-arch/` antes da execução. Não execute a refatoração novamente sobre a versão final esperando reproduzir a auditoria original.

### D.2. Executar a skill

Abra individualmente a pasta `code-smells-project`, `ecommerce-api-legacy` ou `task-manager-api` no VS Code. Abra o Copilot Chat em modo Agent e invoque `/refactor-arch`. Confira a identificação da stack e o relatório da Fase 2. Revise o plano e aprove explicitamente a Fase 3 somente se estiver de acordo. O agente deve registrar as validações e limitações e não realizar push automático. A disponibilidade do comando depende do suporte a Agent Skills na instalação utilizada.

### D.3. Validar as aplicações refatoradas

Execute os comandos no diretório de cada projeto, em Git Bash. Use dados e segredos descartáveis, nunca credenciais reais.

**Projeto 1**

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
export SECRET_KEY="chave-local-temporaria-para-validacao"
python -m unittest discover -s tests -v
python app.py
```

Em outro terminal, consulte `/health`, `/produtos` e confirme que `/admin/query` não está disponível. Consulte o README interno para configuração de banco isolado.

**Projeto 2**

```bash
npm ci
npm test
ADMIN_API_TOKEN=token-admin-teste USER_API_TOKEN=token-usuario-teste npm start
```

Repita os cenários de checkout e relatório administrativo descritos na seção de evidências.

**Projeto 3**

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
SECRET_KEY="mba-projeto3-teste-local" DATABASE_URL="sqlite://" PORT=5000 python app.py
```

Em outro terminal, repita os comandos da seção C.4. Encerre cada servidor com `Ctrl+C`. Os comandos de reprodução não constituem novas evidências de execução.

### D.4. Conferir alterações

```bash
git status --short
git diff --check
git log -3 --oneline
```

Revise os arquivos antes de qualquer commit ou publicação. Não inclua ambientes virtuais, caches, bancos locais, segredos ou configurações pessoais do editor. O push é uma decisão humana.

## Estrutura do repositório

Organização final prevista para a entrega (skill e evidências do Projeto 3 ainda aguardavam versionamento na coleta):

```text
.
├── README.md
├── .gitignore
├── code-smells-project/
│   └── .github/skills/refactor-arch/
├── ecommerce-api-legacy/
│   └── .github/skills/refactor-arch/
├── task-manager-api/
│   └── .github/skills/refactor-arch/
├── docs/evidencias/
│   ├── projeto-1/
│   ├── projeto-2/
│   └── projeto-3/
└── reports/
    ├── audit-project-1.md
    ├── audit-project-2.md
    └── audit-project-3.md
```

Cada cópia da skill contém `SKILL.md` e os cinco arquivos de referência descritos na seção Construção da Skill. As árvores de código detalhadas estão na seção C.2.
