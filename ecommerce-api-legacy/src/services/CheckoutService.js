const { randomBytes, scryptSync } = require('node:crypto');

function hashPassword(password) {
    const salt = randomBytes(16);
    return `${salt.toString('hex')}:${scryptSync(password, salt, 64).toString('hex')}`;
}

class CheckoutService {
    constructor(repository) {
        this.repository = repository;
    }

    async checkout(input) {
        const course = await this.repository.findActiveCourse(input.courseId);
        if (!course) {
            const error = new Error('Curso não encontrado');
            error.status = 404;
            throw error;
        }

        const status = input.card.startsWith('4') ? 'PAID' : 'DENIED';
        if (status === 'DENIED') {
            const error = new Error('Pagamento recusado');
            error.status = 400;
            throw error;
        }

        const passwordHash = hashPassword(input.password);
        return this.repository.checkout({
            name: input.name,
            email: input.email,
            passwordHash,
            courseId: input.courseId,
            amount: course.price,
            status,
        });
    }

    getFinancialReport() {
        return this.repository.getFinancialReport();
    }

    deleteUser(userId) {
        return this.repository.deleteUserWithRelatedRecords(userId);
    }
}

CheckoutService.hashPassword = hashPassword;
module.exports = CheckoutService;
