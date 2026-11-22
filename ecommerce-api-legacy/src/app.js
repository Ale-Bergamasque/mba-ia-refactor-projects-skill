const express = require('express');
const config = require('./config');
const Database = require('./repositories/database');
const LmsRepository = require('./repositories/LmsRepository');
const CheckoutService = require('./services/CheckoutService');
const LmsController = require('./controllers/LmsController');
const { requireAdmin, errorHandler } = require('./middlewares');

async function createApp() {
    const database = new Database(':memory:');
    const repository = new LmsRepository(database);
    await repository.initialize(CheckoutService.hashPassword('123'));

    const service = new CheckoutService(repository);
    const controller = new LmsController(service);

    const app = express();
    app.use(express.json());

    app.post('/api/checkout', controller.checkout);
    app.get('/api/admin/financial-report', requireAdmin(config), controller.financialReport);
    app.delete('/api/users/:id', requireAdmin(config), controller.deleteUser);
    app.use(errorHandler);

    return { app, repository };
}

if (require.main === module) {
    createApp()
        .then(({ app }) => {
            app.listen(config.port, () => {
                console.log(`LMS rodando na porta ${config.port}`);
            });
        })
        .catch(error => {
            console.error('Falha ao inicializar aplicação');
            process.exitCode = 1;
        });
}

module.exports = { createApp };
