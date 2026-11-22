# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
set SECRET_KEY=um-segredo-fornecido-pelo-ambiente
python app.py
```

A aplicação sobe em `http://localhost:5000`. No PowerShell, use `$env:SECRET_KEY = "um-segredo-fornecido-pelo-ambiente"` antes de `python app.py`.

O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot. Os usuários seed recebem senhas hash; para um ambiente descartável, as senhas podem ser fornecidas apenas por `SEED_ADMIN_PASSWORD` e `SEED_CLIENT_PASSWORD`. Nunca coloque credenciais reais no código ou no repositório.

`POST /admin/reset-db` é desabilitado por padrão e sempre fica desabilitado em produção. Para um banco descartável de desenvolvimento/teste, habilite explicitamente `APP_ENV=development` ou `APP_ENV=testing` e `RESET_DB_ENABLED=true`. O reset preserva o administrador autenticado e nunca deve ser executado contra um banco persistente.

Credenciais legadas em texto puro são rehashadas no login bem-sucedido. A migração completa ou uma política de reset/sunset ainda está pendente; usuários legítimos não são bloqueados silenciosamente.

Para executar as regressões isoladas em banco temporário:

```bash
python -m unittest discover -s tests -p "test_*.py"
```
