import hashlib
import os
import unittest
from datetime import timedelta

os.environ['SECRET_KEY'] = 'unit-test-only-secret'
os.environ['DATABASE_URL'] = 'sqlite://'

from app import create_app
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from seed import seed_data
from utils.helpers import utcnow
from werkzeug.security import check_password_hash


class RefactorRegressionTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'unit-test-only-secret',
            'SQLALCHEMY_DATABASE_URI': 'sqlite://'
        })
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_login_rehashes_legacy_password_and_never_serializes_it(self):
        legacy_hash = hashlib.md5(b'valid-password').hexdigest()
        with self.app.app_context():
            user = User(
                name='Test User',
                email='test@example.com',
                password=legacy_hash,
                role='user'
            )
            db.session.add(user)
            db.session.commit()
            user_id = user.id

        response = self.client.post('/login', json={
            'email': 'test@example.com',
            'password': 'valid-password'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('password', response.json['user'])
        self.assertNotIn('password', self.client.get('/users/{}'.format(user_id)).json)
        invalid_login = self.client.post('/login', json={
            'email': 'test@example.com',
            'password': 'wrong-password'
        })
        self.assertEqual(invalid_login.status_code, 401)

        with self.app.app_context():
            migrated = db.session.get(User, user_id)
            self.assertNotEqual(migrated.password, legacy_hash)
            self.assertTrue(check_password_hash(migrated.password, 'valid-password'))

    def test_application_requires_secret_key(self):
        with self.assertRaises(RuntimeError):
            create_app({
                'TESTING': True,
                'SECRET_KEY': None,
                'SQLALCHEMY_DATABASE_URI': 'sqlite://'
            })

    def test_task_listing_preserves_association_fields_and_uses_domain_overdue_rule(self):
        with self.app.app_context():
            user = User(name='Task Owner', email='owner@example.com')
            user.set_password('valid-password')
            category = Category(name='Work')
            task = Task(
                title='Overdue task',
                user=user,
                category=category,
                status='pending'
            )
            db.session.add_all([user, category, task])
            db.session.commit()

        response = self.client.get('/tasks')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]['user_name'], 'Task Owner')
        self.assertEqual(response.json[0]['category_name'], 'Work')
        self.assertIn('overdue', response.json[0])

    def test_malformed_task_and_category_inputs_return_400(self):
        invalid_task = self.client.post('/tasks', json={
            'title': 'Valid title',
            'priority': 'high'
        })
        invalid_search = self.client.get('/tasks/search?priority=high')
        self.assertEqual(invalid_task.status_code, 400)
        self.assertEqual(invalid_search.status_code, 400)

        with self.app.app_context():
            category = Category(name='Existing')
            db.session.add(category)
            db.session.commit()
            category_id = category.id

        invalid_category = self.client.put(
            '/categories/{}'.format(category_id),
            data='null',
            content_type='application/json'
        )
        self.assertEqual(invalid_category.status_code, 400)

    def test_seed_refuses_to_delete_existing_data_without_reset(self):
        with self.app.app_context():
            db.session.add(User(name='Keep me', email='keep@example.com', password='legacy'))
            db.session.commit()

        with self.assertRaises(RuntimeError):
            seed_data(app_instance=self.app)

        with self.app.app_context():
            self.assertEqual(User.query.count(), 1)
            self.assertEqual(User.query.first().email, 'keep@example.com')

    def test_existing_endpoint_contracts_smoke(self):
        with self.app.app_context():
            user = User(name='API User', email='api@example.com', role='user')
            user.set_password('valid-password')
            category = Category(name='API Category')
            task = Task(
                title='API task',
                status='pending',
                priority=2,
                user=user,
                category=category,
                due_date=utcnow() + timedelta(days=3)
            )
            db.session.add_all([user, category, task])
            db.session.commit()
            user_id = user.id
            category_id = category.id
            task_id = task.id

        calls = [
            ('GET', '/', None, 200),
            ('GET', '/health', None, 200),
            ('GET', '/tasks', None, 200),
            ('GET', '/tasks/{}'.format(task_id), None, 200),
            ('POST', '/tasks', {
                'title': 'Created API task',
                'user_id': user_id,
                'category_id': category_id
            }, 201),
            ('PUT', '/tasks/{}'.format(task_id), {'title': 'Updated API task'}, 200),
            ('GET', '/tasks/search?q=API&priority=2&user_id={}'.format(user_id), None, 200),
            ('GET', '/tasks/stats', None, 200),
            ('GET', '/users', None, 200),
            ('GET', '/users/{}'.format(user_id), None, 200),
            ('POST', '/users', {
                'name': 'Second User',
                'email': 'second@example.com',
                'password': 'valid-password'
            }, 201),
            ('GET', '/users/{}/tasks'.format(user_id), None, 200),
            ('POST', '/login', {
                'email': 'api@example.com',
                'password': 'valid-password'
            }, 200),
            ('GET', '/reports/summary', None, 200),
            ('GET', '/reports/user/{}'.format(user_id), None, 200),
            ('GET', '/categories', None, 200),
            ('POST', '/categories', {'name': 'New category'}, 201),
            ('PUT', '/categories/{}'.format(category_id), {'name': 'Renamed category'}, 200),
            ('DELETE', '/categories/{}'.format(category_id), None, 200),
            ('DELETE', '/tasks/{}'.format(task_id), None, 200),
        ]

        created_user_id = None
        for method, path, payload, expected_status in calls:
            response = self.client.open(
                path,
                method=method,
                json=payload
            )
            self.assertEqual(
                response.status_code,
                expected_status,
                '{} {}'.format(method, path)
            )
            if method == 'POST' and path == '/users':
                created_user_id = response.json['id']

        updated_user = self.client.put(
            '/users/{}'.format(created_user_id),
            json={'name': 'Updated Second User'}
        )
        self.assertEqual(updated_user.status_code, 200)
        deleted_user = self.client.delete(
            '/users/{}'.format(created_user_id)
        )
        self.assertEqual(deleted_user.status_code, 200)


if __name__ == '__main__':
    unittest.main()
