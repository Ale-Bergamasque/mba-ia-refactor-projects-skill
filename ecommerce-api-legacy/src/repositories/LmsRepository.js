class LmsRepository {
    constructor(database) {
        this.database = database;
    }

    async initialize(seedPasswordHash) {
        await this.database.run('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)');
        await this.database.run('CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
        await this.database.run('CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)');
        await this.database.run('CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)');
        await this.database.run('CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
        await this.database.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            ['Leonan', 'leonan@fullcycle.com.br', seedPasswordHash],
        );
        await this.database.run(
            'INSERT INTO courses (title, price, active) VALUES (?, ?, ?), (?, ?, ?)',
            ['Clean Architecture', 997, 1, 'Docker', 497, 1],
        );
        const enrollment = await this.database.run(
            'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
            [1, 1],
        );
        await this.database.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollment.lastID, 997, 'PAID'],
        );
    }

    findActiveCourse(courseId) {
        return this.database.get(
            'SELECT * FROM courses WHERE id = ? AND active = 1',
            [courseId],
        );
    }

    findUserByEmail(email) {
        return this.database.get('SELECT id FROM users WHERE email = ?', [email]);
    }

    async checkout({ name, email, passwordHash, courseId, amount, status }) {
        await this.database.run('BEGIN');
        try {
            let user = await this.findUserByEmail(email);
            if (!user) {
                const created = await this.database.run(
                    'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
                    [name, email, passwordHash],
                );
                user = { id: created.lastID };
            }

            const enrollment = await this.database.run(
                'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
                [user.id, courseId],
            );
            await this.database.run(
                'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
                [enrollment.lastID, amount, status],
            );
            await this.database.run(
                "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
                [`Checkout curso ${courseId} por ${user.id}`],
            );
            await this.database.run('COMMIT');
            return { enrollmentId: enrollment.lastID };
        } catch (error) {
            await this.database.run('ROLLBACK');
            throw error;
        }
    }

    async getFinancialReport() {
        const rows = await this.database.all(`
            SELECT c.id, c.title, e.id AS enrollment_id, u.name AS student_name,
                   p.amount, p.status
            FROM courses c
            LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN users u ON u.id = e.user_id
            LEFT JOIN payments p ON p.enrollment_id = e.id
            ORDER BY c.id
        `);

        const reportByCourse = new Map();
        for (const row of rows) {
            if (!reportByCourse.has(row.id)) {
                reportByCourse.set(row.id, { course: row.title, revenue: 0, students: [] });
            }
            const course = reportByCourse.get(row.id);
            if (row.enrollment_id) {
                if (row.status === 'PAID') course.revenue += row.amount;
                course.students.push({
                    student: row.student_name || 'Unknown',
                    paid: row.status === 'PAID' ? row.amount : 0,
                });
            }
        }
        return [...reportByCourse.values()];
    }

    async deleteUserWithRelatedRecords(userId) {
        await this.database.run('BEGIN');
        try {
            await this.database.run(
                'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
                [userId],
            );
            await this.database.run('DELETE FROM enrollments WHERE user_id = ?', [userId]);
            const deleted = await this.database.run('DELETE FROM users WHERE id = ?', [userId]);
            await this.database.run('COMMIT');
            return deleted.changes;
        } catch (error) {
            await this.database.run('ROLLBACK');
            throw error;
        }
    }

    close() {
        return this.database.close();
    }
}

module.exports = LmsRepository;
