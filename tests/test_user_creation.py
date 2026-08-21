import unittest

from app import app, db
from app.models import User, create_user


class UserCreationTests(unittest.TestCase):
    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_duplicate_username_rolls_back_cleanly(self):
        user1, error1 = create_user('john', 'john@example.com')
        self.assertIsNotNone(user1)
        self.assertIsNone(error1)

        user2, error2 = create_user('john', 'john2@example.com')
        self.assertIsNone(user2)
        self.assertIn('already exists', error2)

        remaining = db.session.execute(db.select(User)).scalars().all()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0].username, 'john')


if __name__ == '__main__':
    unittest.main()
