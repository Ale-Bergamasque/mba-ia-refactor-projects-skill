# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

Configure `SECRET_KEY` com um valor aleatório antes de iniciar. Em PowerShell:

```powershell
pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(32))")
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. `DATABASE_URL` pode apontar para outro banco; sem essa variável, é usado o SQLite local (`tasks.db`). As configurações SMTP (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER` e `SMTP_PASSWORD`) só são necessárias se o serviço de e-mail for utilizado.

`python seed.py` popula um banco vazio com dados de exemplo e recusa sobrescrever dados existentes. `python seed.py --reset` apaga e recria os dados; use somente em um banco descartável.

Os testes automatizados podem ser executados com `python -m unittest discover -s tests`.
