import os
import tempfile
import unittest
from io import BytesIO

from werkzeug.datastructures import FileStorage

from app import create_app, db
from app.main.routes import MAX_VIDEO_SIZE, save_post_media
from app.models import Post, User
from config import Config


class PostComposerConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite://'


class PostComposerCase(unittest.TestCase):
    def setUp(self):
        self.uploads = tempfile.TemporaryDirectory()
        PostComposerConfig.UPLOAD_FOLDER = self.uploads.name
        self.app = create_app(PostComposerConfig)
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self.user = User(username='writer', email='writer@example.com')
        self.user.set_password('password')
        self.other_user = User(username='reader', email='reader@example.com')
        self.other_user.set_password('password')
        db.session.add_all([self.user, self.other_user])
        db.session.commit()

        self.client = self.app.test_client()
        with self.client.session_transaction() as session:
            session['_user_id'] = str(self.user.id)
            session['_fresh'] = True

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
        self.uploads.cleanup()

    def test_feed_opens_post_composer_from_navigation(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'data-open-composer', response.data)
        self.assertIn(b'class="side-post-button"', response.data)
        self.assertIn(b'<dialog class="composer-dialog" id="post-dialog"', response.data)
        self.assertIn(b'data-open-on-load="false"', response.data)
        self.assertNotIn(b'id="post-dialog" open', response.data)

        invalid_response = self.client.post('/', data={'title': '', 'post': ''})
        self.assertEqual(invalid_response.status_code, 200)
        self.assertIn(b'data-open-on-load="true"', invalid_response.data)

    def test_explore_can_open_composer_and_publish(self):
        response = self.client.get('/explore')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'class="composer-dialog"', response.data)
        self.assertIn(b'action="/explore"', response.data)

        response = self.client.post('/explore', data={
            'title': 'Posted from explore',
            'post': 'Hello from Explore',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/explore')
        post = db.session.scalar(
            db.select(Post).where(Post.title == 'Posted from explore'))
        self.assertIsNotNone(post)

    def test_following_has_a_dedicated_feed_route(self):
        response = self.client.get('/following')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'# following', response.data)
        self.assertIn(b'class="side-link active" href="/following"', response.data)
        self.assertIn(b'action="/following"', response.data)

    def test_create_and_edit_post_with_markdown_and_image(self):
        response = self.client.post('/', data={
            'title': 'A photo post',
            'post': '**Hello** from Markdown',
            'media': (BytesIO(b'image data'), 'photo.png'),
        }, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 302)

        post = db.session.scalar(db.select(Post))
        self.assertEqual(post.title, 'A photo post')
        self.assertEqual(post.body, '**Hello** from Markdown')
        self.assertEqual(post.media_type, 'image')
        self.assertTrue(os.path.isfile(os.path.join(
            self.uploads.name, os.path.basename(post.media_path))))
        response = self.client.get('/')
        self.assertIn(b'<strong>Hello</strong>', response.data)

        response = self.client.post(f'/post/{post.id}/edit', data={
            'title': 'Updated title',
            'post': 'Updated **body**',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/user/writer')
        self.assertEqual(self.client.get(response.headers['Location']).status_code, 200)
        db.session.refresh(post)
        self.assertEqual(post.title, 'Updated title')
        self.assertEqual(post.body, 'Updated **body**')
        self.assertEqual(post.media_type, 'image')
        response = self.client.get(f'/post/{post.id}/edit')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Updated **body**', response.data)
        self.assertIn(b'<dialog class="composer-dialog" id="post-dialog"', response.data)
        self.assertIn(b'dialog.showModal()', response.data)
        self.assertIn(f'action="/post/{post.id}/edit"'.encode(), response.data)

    def test_only_author_can_edit_post(self):
        post = Post(title='Private edit', body='', author=self.user)
        db.session.add(post)
        db.session.commit()
        with self.client.session_transaction() as session:
            session['_user_id'] = str(self.other_user.id)

        response = self.client.get(f'/post/{post.id}/edit')
        self.assertEqual(response.status_code, 403)

    def test_video_limit_is_30_mib(self):
        class SizedStream:
            def __init__(self, size):
                self.size = size
                self.position = 0

            def seek(self, offset, whence=0):
                self.position = self.size if whence == os.SEEK_END else offset

            def tell(self):
                return self.position

        upload = FileStorage(stream=SizedStream(MAX_VIDEO_SIZE + 1), filename='clip.mp4')
        with self.assertRaisesRegex(ValueError, '30 MB'):
            save_post_media(upload)


if __name__ == '__main__':
    unittest.main()
