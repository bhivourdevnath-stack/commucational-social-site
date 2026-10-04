import unittest

from app import create_app, db
from app.models import User
from config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite://'


class UserCreationTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_duplicate_username_rolls_back_cleanly(self):
        user1 = User(username='john', email='john@example.com')
        user2 = User(username='john', email='john2@example.com')
        db.session.add(user1)
        db.session.commit()
        db.session.add(user2)
        with self.assertRaises(Exception):
            db.session.commit()
        db.session.rollback()

        remaining = db.session.execute(db.select(User)).scalars().all()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0].username, 'john')


if __name__ == '__main__':
    unittest.main()
