function getRequiredEnv(name) {
    const value = process.env[name];
    if (!value) throw new Error(`${name} must be configured`);
    return value;
}

const config = {
    port: Number(process.env.PORT || 3000),
    adminApiToken: getRequiredEnv('ADMIN_API_TOKEN'),
    userApiToken: process.env.USER_API_TOKEN || null,
};

module.exports = config;
