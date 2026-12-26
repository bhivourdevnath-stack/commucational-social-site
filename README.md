# <a href="https://git.io/typing-svg"><img src="https://readme-typing-svg.demolab.com?font=Pirata+One&size=70&pause=1000&color=F7F7F7&vCenter=true&width=435&height=100&lines=Bialk" alt="Typing SVG" /></a>

```( still building in progress )```

**A modern social microblog built for gen-z conversations.**

Bialk is a full-featured social networking web application where people can share short posts, upload images or videos, follow other users, discover new conversations, send direct messages, translate posts, and manage their profiles.

I am just being polite , actually people can post more then simple blog.

The project uses a Flask-based server-side application and is designed to be easy to run, review, and judge in a local competition environment.




<img src="pic\test_whole.gif"/>

## Why the hack u will use Bialk ?

Bialk combines the simplicity of a microblog with practical community features:

- A personalized following feed and a public explore feed
- Rich post creation with titles and Markdown
- Profile and following communities
- Direct messages with unread-message notifications
- Full-text post search
- Automatic language detection and on-demand translation
- Background tasks and data export
- Secure account registration and password recovery



``` 
BTW im a dumb so i cant use algoritom for feed  
tho, i will improve the backend server and frontend 
```





## Key Features

### Social Feed ( also need many fix )


<img src="pic\Screenshot 2026-12-23 225319.png"/>

<img src="pic\Screenshot 2026-12-24 151732.png" />

- Home and Following feeds
- Public Explore feed
- Pagination for large timelines
- Follow and unfollow users
- Follower and following counts
- Profile popovers

### Posts ( im still trying improve this ,,,,,)


<img width="800" height="440" alt="image" src="pic/download.gif" />

- Post title and body
- Markdown rendering
- Language detection
- Image, GIF, and WebP uploads
- MP4, WebM, and MOV uploads
- Image limit: 10 MB
- Video limit: 30 MB
- Edit and remove post media

### Communication ( still a alpha ,,, version ) 


<img src="pic\msg_test.gif"/>

- Direct-message conversations
- Unread-message notifications
- Live notification polling
- Email-based password reset

### Discovery and Accessibility

<div align="center"><i>still in progress</i></div>


- Full-text Elasticsearch search when configured
- Automatic post-language detection
- LibreTranslate-compatible translation
- Multi-language interface support
- Responsive Bootstrap UI

### Account and API

- Registration and login
- Password hashing with Werkzeug (need configuration)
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



# U can skip from now, rest is boring stuff

## Quick start

### Prerequisites

- Python 3.10 or newer
- Windows PowerShell

### Run locally

1. Clone the repository and enter the project directory:

```powershell
git clone https://github.com/bhivourdevnath-stack/commucational-social-site.git
cd commucational-social-site
```

2. Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install the dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

4. Initialize the database:

```powershell
flask db upgrade
```

5. Start the development server:

```powershell
flask run
```

Open `http://127.0.0.1:5000` in your browser.

An optional `.env` file can be used to configure a secret key and integrations:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///app.db
```

Redis, Elasticsearch, SMTP mail, and LibreTranslate are optional for the core local experience.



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

## Future Improvements

- Enhanced moderation tools
- Expanded media formats and image processing
- Real-time WebSocket messaging
- Mobile application support
- Production Redis and Elasticsearch deployment
- Account privacy controls
- Post reactions and expanded community discovery


` Im being real , i will do those `


## License

This project is licensed under the [MIT License](LICENSE.md).


