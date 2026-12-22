# Bialk

**A modern social microblog built for meaningful conversations.**

Bialk is a full-featured social networking web application where people can share short posts, upload images or videos, follow other users, discover new conversations, send direct messages, translate posts, and manage their profiles.

The project uses a Flask-based server-side application and is designed to be easy to run, review, and judge in a local competition environment.

## Why Bialk?

Bialk combines the simplicity of a microblog with practical community features:

- A personalized following feed and a public explore feed
- Rich post creation with titles and Markdown
- Profile and following communities
- Direct messages with unread-message notifications
- Full-text post search
- Automatic language detection and on-demand translation
- Background tasks and data export
- Secure account registration and password recovery



## Quick Start

### Requirements

- Windows 10/11
- Python 3.13 or newer
- A terminal
- Optional: Redis and Elasticsearch for advanced background-task and search features

### 1. Create an environment

```powershell
cd D:\bfile\microblog
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Initialize the database

The included SQLite database can be used directly for a demo. For a fresh database:

```powershell
flask --app microblog.py db upgrade
```

### 4. Run Bialk

```powershell
flask --app microblog.py run --debug
```

Open <http://127.0.0.1:5000>.

### 5. Try the main demo flow

1. Register a new account.
2. Open **Explore** and publish a post with text and optional media.
3. Follow another account.
4. Open **Following** to view posts from followed users.
5. Open a profile to edit the bio or follow the user.
6. Send a direct message and observe the unread-message badge.
7. Search for posts or translate a post into another language.

## Key Features

### Social Feed

- Home and Following feeds
- Public Explore feed
- Pagination for large timelines
- Follow and unfollow users
- Follower and following counts
- Profile popovers

### Posts

- Post title and body
- Markdown rendering
- Language detection
- Image, GIF, and WebP uploads
- MP4, WebM, and MOV uploads
- Image limit: 10 MB
- Video limit: 30 MB
- Edit and remove post media

### Communication

- Direct-message conversations
- Unread-message notifications
- Live notification polling
- Email-based password reset

### Discovery and Accessibility

- Full-text Elasticsearch search when configured
- Automatic post-language detection
- LibreTranslate-compatible translation
- Multi-language interface support
- Responsive Bootstrap UI

### Account and API

- Registration and login
- Password hashing with Werkzeug
- Profile editing
- REST-style user API
- API bearer tokens
- Paginated API responses
- User, follower, and following resources

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite by default; SQLAlchemy and Flask-Migrate |
| Authentication | Flask-Login, Werkzeug password hashing |
| Forms and UI | Flask-WTF, Jinja, Bootstrap 5 |
| Search | Elasticsearch |
| Tasks | Redis and RQ |
| Email | Flask-Mail / SMTP |
| Translation | LibreTranslate-compatible API |
| Internationalization | Flask-Babel |
| API | Flask REST-style JSON endpoints |

## Project Structure

```text
app/
  auth/       Registration, login, logout, and password reset
  main/       Feeds, profiles, posts, messages, and search
  api/        JSON API, pagination, tokens, and user resources
  templates/  Jinja pages and reusable components
  static/     Custom CSS and uploaded media
  models.py   Users, posts, messages, notifications, and tasks
migrations/   Database migration history
tests/        User, follow-route, and post-composer tests
config.py     Environment-based application configuration
microblog.py  Flask application entry point
tests.py      Core model test suite
```

## Configuration

Create a `.env` file in the project root for optional integrations:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///app.db

# Mail and password reset
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@example.com
MAIL_PASSWORD=your-app-password

# Optional services
REDIS_URL=redis://
ELASTICSEARCH_URL=http://localhost:9200
LT_API_URL=http://localhost:5000/translate
LT_API_KEY=
```

Core account and posting features work without Redis, Elasticsearch, mail, or translation services. Optional features are disabled or use safe fallbacks when their configuration is absent.

## Testing

Run the main model tests:

```powershell
python tests.py
```

Run the focused route and feature tests:

```powershell
python -m unittest discover -s tests -v
```

## API Overview

The application exposes JSON resources under `/api`.

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/tokens` | Obtain an API token |
| `GET` | `/api/users/<id>` | Get a user |
| `PUT` | `/api/users/<id>` | Update a user |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/<id>/followers` | List followers |
| `GET` | `/api/users/<id>/following` | List followed users |

API resources use the same SQLAlchemy-backed data model as the web interface.

## Evaluation Notes

- The quickest way to evaluate the project is to register two accounts and try following, posting, media uploads, and direct messages.
- Media uploaded during local testing is stored in `app/static/uploads/`.
- Search and background-task demonstrations require the related external services.
- The included `app.db` is suitable for a local demo; use database migrations when setting up a new environment.

## Future Improvements

- Enhanced moderation tools
- Expanded media formats and image processing
- Real-time WebSocket messaging
- Mobile application support
- Production Redis and Elasticsearch deployment
- Account privacy controls
- Post reactions and expanded community discovery

## License

This project is provided for educational and competition purposes.
