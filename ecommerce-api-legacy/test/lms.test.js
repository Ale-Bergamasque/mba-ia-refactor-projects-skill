process.env.ADMIN_API_TOKEN = 'test-admin-token';
process.env.USER_API_TOKEN = 'test-user-token';

const test = require('node:test');
const assert = require('node:assert/strict');
const { createApp } = require('../src/app');

test('checkout preserves positive and rejected responses', async () => {
    const { app, repository } = await createApp();
    const server = app.listen(0);
    await new Promise(resolve => server.once('listening', resolve));
    const baseUrl = `http://127.0.0.1:${server.address().port}`;

    try {
        const positive = await fetch(`${baseUrl}/api/checkout`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
                usr: 'Regression User',
                eml: 'regression@example.test',
                pwd: 'safe-test-password',
                c_id: 2,
                card: '4111111111111111',
            }),
        });
        assert.equal(positive.status, 200);
        const positiveBody = await positive.json();
        assert.equal(typeof positiveBody.enrollment_id, 'number');
        assert.equal(positiveBody.msg, 'Sucesso');

        const rejected = await fetch(`${baseUrl}/api/checkout`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
                usr: 'Rejected User',
                eml: 'rejected@example.test',
                pwd: 'safe-test-password',
                c_id: 1,
                card: '5111111111111111',
            }),
        });
        assert.equal(rejected.status, 400);

        const invalid = await fetch(`${baseUrl}/api/checkout`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ usr: 'Invalid', eml: 'not-an-email', c_id: 2, card: '4111' }),
        });
        assert.equal(invalid.status, 400);

        const missingPassword = await fetch(`${baseUrl}/api/checkout`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
                usr: 'Missing Password',
                eml: 'missing-password@example.test',
                c_id: 2,
                card: '4111111111111111',
            }),
        });
        assert.equal(missingPassword.status, 400);

        const blankPassword = await fetch(`${baseUrl}/api/checkout`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
                usr: 'Blank Password',
                eml: 'blank-password@example.test',
                pwd: '   ',
                c_id: 2,
                card: '4111111111111111',
            }),
        });
        assert.equal(blankPassword.status, 400);
    } finally {
        await new Promise(resolve => server.close(resolve));
        await repository.close();
    }
});

test('administrative routes enforce authentication and authorization', async () => {
    const { app, repository } = await createApp();
    const server = app.listen(0);
    await new Promise(resolve => server.once('listening', resolve));
    const baseUrl = `http://127.0.0.1:${server.address().port}`;

    try {
        const missing = await fetch(`${baseUrl}/api/admin/financial-report`);
        assert.equal(missing.status, 401);

        const invalid = await fetch(`${baseUrl}/api/admin/financial-report`, {
            headers: { authorization: 'Bearer invalid-token' },
        });
        assert.equal(invalid.status, 401);

        const forbidden = await fetch(`${baseUrl}/api/admin/financial-report`, {
            headers: { authorization: 'Bearer test-user-token' },
        });
        assert.equal(forbidden.status, 403);

        const authorized = await fetch(`${baseUrl}/api/admin/financial-report`, {
            headers: { authorization: 'Bearer test-admin-token' },
        });
        assert.equal(authorized.status, 200);
        assert.ok(Array.isArray(await authorized.json()));

        const deleteForbidden = await fetch(`${baseUrl}/api/users/1`, {
            method: 'DELETE',
            headers: { authorization: 'Bearer test-user-token' },
        });
        assert.equal(deleteForbidden.status, 403);

        const deleteAuthorized = await fetch(`${baseUrl}/api/users/1`, {
            method: 'DELETE',
            headers: { authorization: 'Bearer test-admin-token' },
        });
        assert.equal(deleteAuthorized.status, 200);
    } finally {
        await new Promise(resolve => server.close(resolve));
        await repository.close();
    }
});
