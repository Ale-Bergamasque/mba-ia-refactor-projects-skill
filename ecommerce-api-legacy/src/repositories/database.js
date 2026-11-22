const sqlite3 = require('sqlite3').verbose();

class Database {
    constructor(filename = ':memory:') {
        this.db = new sqlite3.Database(filename);
    }

    run(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.run(sql, params, function onRun(error) {
                if (error) reject(error);
                else resolve({ lastID: this.lastID, changes: this.changes });
            });
        });
    }

    get(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.get(sql, params, (error, row) => {
                if (error) reject(error);
                else resolve(row);
            });
        });
    }

    all(sql, params = []) {
        return new Promise((resolve, reject) => {
            this.db.all(sql, params, (error, rows) => {
                if (error) reject(error);
                else resolve(rows || []);
            });
        });
    }

    close() {
        return new Promise((resolve, reject) => {
            this.db.close(error => error ? reject(error) : resolve());
        });
    }
}

module.exports = Database;
