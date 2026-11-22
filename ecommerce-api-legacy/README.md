# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
ADMIN_API_TOKEN=token-descartavel USER_API_TOKEN=token-nao-admin npm start
```

O contrato de `POST /api/checkout` exige o campo `pwd`. Ele deve ser uma string não vazia; requisições sem senha ou com apenas espaços são rejeitadas com `400`.

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.
