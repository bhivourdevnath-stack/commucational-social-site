import unittest

from app import create_app, db
from app.models import User
from config import Config


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite://'


class FollowRouteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()

        self.follower = User(username='john', email='john@example.com')
        self.followed = User(username='susan', email='susan@example.com')
        db.session.add_all([self.follower, self.followed])
        db.session.commit()

        self.client = self.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = str(self.follower.id)
            session['_fresh'] = True

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_page_renders_follow_form(self):
        response = self.client.get('/user/susan')

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'action="/follow/susan"', response.data)

    def test_follow_route_follows_user(self):
        response = self.client.post('/follow/susan')

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/user/susan')
        self.assertTrue(self.follower.is_following(self.followed))


if __name__ == '__main__':
    unittest.main()
