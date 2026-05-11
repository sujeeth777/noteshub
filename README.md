# NotesHub - A Modern Notes Sharing Platform

[![CI/CD Pipeline](https://github.com/yourorg/notesapp/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/yourorg/notesapp/actions)
[![codecov](https://codecov.io/gh/yourorg/notesapp/branch/main/graph/badge.svg)](https://codecov.io/gh/yourorg/notesapp)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A secure, scalable platform for sharing and discovering study notes with community ratings, file storage, and real-time statistics.

## Features

✨ **Core Features**
- User authentication and secure account management
- Upload and share study notes (PDF, TXT, DOC, DOCX)
- Community ratings (1-5 stars) and comments
- Real-time view and download counts
- Advanced search and filtering
- Public/private note sharing
- User profiles and activity tracking
- Responsive cyber-themed UI

🔒 **Security**
- HTTPS/TLS encryption
- Password hashing with bcrypt
- Rate limiting and CSRF protection
- Input validation and output encoding
- Regular security audits

📊 **Analytics**
- View statistics per note
- Download tracking
- User engagement metrics
- Anonymized analytics

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 14+ (for production)
- Docker and Docker Compose (optional)
- Git

### Local Development Setup

#### Option 1: Direct Installation

```bash
# Clone the repository
git clone https://github.com/yourorg/notesapp.git
cd notesapp

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1

# Copy environment file and configure
cp .env.example .env
# Edit .env and set SECRET_KEY, DATABASE_URL, etc.

# Install dependencies
pip install -r requirements.txt

# Initialize database
flask db upgrade

# Create admin user (optional)
flask shell
>>> from models import db, User
>>> admin = User(username='admin', email='admin@example.com')
>>> admin.set_password('secure-password')
>>> db.session.add(admin)
>>> db.session.commit()
>>> exit()

# Run development server
flask run
# Visit: http://localhost:5000
```

#### Option 2: Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/yourorg/notesapp.git
cd notesapp

# Copy environment file
cp .env.example .env

# Start services
docker-compose up -d

# Initialize database
docker-compose exec web flask db upgrade

# Visit: http://localhost:5000
```

### Environment Configuration

Edit `.env` file with:

```env
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=your-random-secret-key-here
DATABASE_URL=sqlite:///database.db
LOG_LEVEL=DEBUG
```

For production, use:
```env
FLASK_ENV=production
SECRET_KEY=<generate-with-secrets.token_hex(32)>
DATABASE_URL=postgresql://user:password@host:5432/notesapp
SESSION_COOKIE_SECURE=True
```

## Project Structure

```
notesapp/
├── app/
│   ├── __init__.py           # App factory
│   ├── auth.py               # Authentication routes
│   ├── notes.py              # Note CRUD routes
│   └── main.py               # Main/explore routes
├── models.py                 # Database models (User, Note, Rating, Comment)
├── forms.py                  # WTForms validation
├── config.py                 # Configuration classes
├── templates/                # Jinja2 templates
│   ├── base.html
│   ├── index.html
│   ├── explore.html
│   ├── note_detail.html
│   └── ...
├── static/
│   └── style.css             # Cyber-themed CSS
├── tests/                    # Unit and integration tests
├── migrations/               # Database migrations (Flask-Migrate)
├── uploads/                  # User-uploaded files
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
├── PRIVACY.md                # Privacy Policy
├── TERMS.md                  # Terms of Service
└── SECURITY.md               # Security Policy
```

## Running Tests

```bash
# Run all tests with coverage
pytest tests/ -v --cov=app --cov=models --cov=forms

# Run specific test file
pytest tests/test_auth.py -v

# Run with markers
pytest tests/ -m unit -v
pytest tests/ -m integration -v
```

## Database Migrations

```bash
# Create new migration (after model changes)
flask db migrate -m "Description of changes"

# Review migration file in migrations/versions/

# Apply migration
flask db upgrade

# Rollback to previous version
flask db downgrade
```

## Deployment

### AWS EC2 + RDS

1. **Create RDS PostgreSQL instance**
```bash
# Connection string format
DATABASE_URL=postgresql://user:password@db.region.rds.amazonaws.com:5432/notesapp
```

2. **Deploy with Docker**
```bash
# Build image
docker build -t notesapp:1.0.0 .

# Push to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account>.dkr.ecr.us-east-1.amazonaws.com
docker tag notesapp:1.0.0 <account>.dkr.ecr.us-east-1.amazonaws.com/notesapp:1.0.0
docker push <account>.dkr.ecr.us-east-1.amazonaws.com/notesapp:1.0.0
```

3. **Set environment variables in deployment**
```bash
export FLASK_ENV=production
export SECRET_KEY=<generate-random>
export DATABASE_URL=<rds-connection>
export SENTRY_DSN=<your-sentry-dsn>
```

### Heroku

```bash
# Create Procfile
echo "web: gunicorn app:app" > Procfile

# Login and create app
heroku login
heroku create notesapp

# Add buildpacks
heroku buildpacks:add heroku/python

# Set environment variables
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
heroku config:set DATABASE_URL=<postgresql-url>

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

## Security Best Practices

- ✅ Always use HTTPS in production
- ✅ Set `SECRET_KEY` to a strong random value
- ✅ Use strong, unique database passwords
- ✅ Enable rate limiting and CSRF protection
- ✅ Regularly update dependencies
- ✅ Rotate secrets periodically
- ✅ Monitor logs and errors with Sentry
- ✅ Run regular security audits
- ✅ Review uploaded content for policy violations
- ✅ Maintain database backups

See [SECURITY.md](SECURITY.md) for detailed security policies.

## Legal & Compliance

- [Privacy Policy](PRIVACY.md) - How we handle your data
- [Terms of Service](TERMS.md) - Rules and responsibilities
- [Security Policy](SECURITY.md) - Security practices and vulnerability reporting
- GDPR compliant for EU users
- CCPA compliant for California users

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Ensure all tests pass and code follows PEP 8 standards:
```bash
black app models forms config
flake8 app models forms config
pytest tests/ --cov
```

## Performance Optimization

- Database indexes on frequently queried columns
- Query optimization with SQLAlchemy eager loading
- Caching with Redis for sessions and expensive queries
- CDN for static assets
- Pagination for large result sets
- Connection pooling for database efficiency

## Monitoring & Logging

- Sentry integration for error tracking
- Structured logging with JSON format
- Prometheus metrics for performance monitoring
- Application health checks at `/health`
- Load balancer readiness probes

## Support

- **Issues**: [GitHub Issues](https://github.com/yourorg/notesapp/issues)
- **Email**: [support@notesapp.com](mailto:support@notesapp.com)
- **Documentation**: [Wiki](https://github.com/yourorg/notesapp/wiki)

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## Acknowledgments

- Flask and SQLAlchemy teams
- Contributors and community members
- Security researchers and pen testers

---

**Made with ❤️ by the NotesHub Team**

For more information, visit [notesapp.com](https://notesapp.com) (coming soon!)
