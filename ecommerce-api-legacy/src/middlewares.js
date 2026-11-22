function requireAdmin(config) {
    return (req, res, next) => {
        const header = req.headers.authorization;
        if (!header || !header.startsWith('Bearer ')) {
            return res.sendStatus(401);
        }

        const token = header.slice('Bearer '.length);
        if (token === config.adminApiToken) return next();
        if (config.userApiToken && token === config.userApiToken) return res.sendStatus(403);
        return res.sendStatus(401);
    };
}

function errorHandler(error, req, res, next) {
    if (res.headersSent) return next(error);
    const status = error.status || 500;
    if (status >= 500) console.error('Request failed');
    if (status === 404) return res.status(status).send(error.message);
    if (status === 400) return res.status(status).send(error.message);
    res.status(status).send('Erro interno');
}

module.exports = { requireAdmin, errorHandler };
