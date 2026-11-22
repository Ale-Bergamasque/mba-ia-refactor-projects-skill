class LmsController {
    constructor(service) {
        this.service = service;
    }

    checkout = async (req, res, next) => {
        try {
            const input = req.body;
            if (!input.usr || !input.eml || !input.pwd || !input.c_id || !input.card) {
                return res.status(400).send('Bad Request');
            }
            if (
                typeof input.usr !== 'string'
                || typeof input.eml !== 'string'
                || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(input.eml)
                || typeof input.pwd !== 'string'
                || input.pwd.trim().length === 0
                || !Number.isInteger(Number(input.c_id))
                || Number(input.c_id) <= 0
                || typeof input.card !== 'string'
                || !/^\d{12,19}$/.test(input.card)
            ) {
                return res.status(400).send('Bad Request');
            }

            const result = await this.service.checkout({
                name: input.usr,
                email: input.eml,
                password: input.pwd,
                courseId: Number(input.c_id),
                card: input.card,
            });
            return res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
        } catch (error) {
            next(error);
        }
    };

    financialReport = async (req, res, next) => {
        try {
            const report = await this.service.getFinancialReport();
            res.json(report);
        } catch (error) {
            next(error);
        }
    };

    deleteUser = async (req, res, next) => {
        try {
            await this.service.deleteUser(Number(req.params.id));
            res.send('Usuário deletado, junto com matrículas e pagamentos relacionados.');
        } catch (error) {
            next(error);
        }
    };
}

module.exports = LmsController;
