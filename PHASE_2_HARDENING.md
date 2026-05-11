# Phase 2: Production Hardening Implementation Guide

Ready to harden your app for serious production use? This guide adds rate limiting, security headers, and structured logging.

**Time to implement: 1-2 hours**  
**Impact: +3 security layers + professional monitoring**

## Part 1: Rate Limiting (30 minutes)

Rate limiting prevents brute-force attacks and abuse. We'll protect auth endpoints.

### Step 1: Enable in app/__init__.py

Open `app/__init__.py` and add after imports:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"  # Use Redis in production
)
```

Then in `create_app()` after `app = Flask(__name__)`:

```python
limiter.init_app(app)
```

### Step 2: Protect Auth Routes (app/auth.py)

Update the login and register routes:

```python
from app import limiter  # Add this import

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")  # 5 attempts per minute per IP
def login():
    """User login route - rate limited to prevent brute force"""
    # ... rest of code unchanged ...

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("3 per hour")  # 3 registrations per hour per IP
def register():
    """User registration route - rate limited"""
    # ... rest of code unchanged ...
```

### Step 3: Test Rate Limiting

```bash
# Run in a loop to hit the limit
for i in {1..6}; do
  curl -X POST http://localhost:5000/login \
    -d "username=test&password=test"
  echo "Attempt $i"
done

# 6th attempt should return 429 (Too Many Requests)
```

### For Production: Use Redis

Replace `storage_uri="memory://"` with:

```python
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="redis://redis:6379",  # Docker service name
    default_limits=["200 per day", "50 per hour"]
)
```

The redis service is already in `docker-compose.yml`, so just uncomment if using Docker.

---

## Part 2: Security Headers (30 minutes)

Add protective HTTP headers to prevent common attacks (XSS, clickjacking, etc).

### Step 1: Create Security Header Middleware

Create `app/security.py`:

```python
"""Security middleware for production hardening."""


def setup_security_headers(app):
    """Configure security headers on all responses."""
    
    @app.after_request
    def set_security_headers(response):
        """Add security headers to response."""
        
        # Prevent clickjacking (don't allow embedding in iframes)
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        
        # Prevent MIME type sniffing
        response.headers['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS protection in older browsers
        response.headers['X-XSS-Protection'] = '1; mode=block'
        
        # Content Security Policy - restrict resource origins
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "  # Allow inline styles for theme
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'self'"
        )
        
        # Referrer Policy
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # HSTS (HTTPS only, for production with SSL)
        if app.config.get('PRODUCTION'):
            response.headers['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains'
            )
        
        return response
    
    return app
```

### Step 2: Enable in app/__init__.py

```python
from app.security import setup_security_headers

def create_app(config_name='development'):
    # ... existing code ...
    
    setup_security_headers(app)
    
    # ... rest of function ...
```

### Step 3: Test Headers

```bash
curl -I http://localhost:5000/

# Should show:
# X-Frame-Options: SAMEORIGIN
# X-Content-Type-Options: nosniff
# Content-Security-Policy: ...
```

---

## Part 3: Structured Logging (1 hour)

Professional logging enables monitoring, debugging, and compliance audits.

### Step 1: Create Logger Configuration

Create `app/logging_config.py`:

```python
"""Logging configuration for production."""
import logging
import json
import os
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Format logs as JSON for easy parsing by log aggregators."""
    
    def format(self, record):
        """Format record as JSON."""
        log_obj = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
            'path': record.pathname,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_obj['exception'] = self.formatException(record.exc_info)
        
        # Add request info if available
        try:
            from flask import request
            log_obj['request_id'] = request.id if hasattr(request, 'id') else None
            log_obj['ip'] = request.remote_addr
            log_obj['method'] = request.method
            log_obj['path'] = request.path
        except (ImportError, RuntimeError):
            pass
        
        return json.dumps(log_obj)


def setup_logging(app):
    """Configure logging for the application."""
    
    log_level = os.environ.get('LOG_LEVEL', 'INFO')
    
    # Remove default handlers
    app.logger.handlers.clear()
    
    # Console handler (for CloudWatch, Heroku logs, etc.)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_formatter = JSONFormatter()
    console_handler.setFormatter(console_formatter)
    app.logger.addHandler(console_handler)
    
    # File handler (for local debugging)
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = logging.FileHandler('logs/app.log')
    file_handler.setLevel(log_level)
    file_handler.setFormatter(console_formatter)
    app.logger.addHandler(file_handler)
    
    app.logger.setLevel(log_level)
    
    # Log app startup
    app.logger.info('Application initialized', extra={
        'environment': app.config.get('ENV'),
        'debug': app.debug
    })


# Convenience logging functions
def log_user_action(user_id, action, details=None):
    """Log important user actions for audit."""
    from flask import current_app
    current_app.logger.info(
        f'User action: {action}',
        extra={'user_id': user_id, 'action': action, 'details': details}
    )


def log_error(message, error=None):
    """Log application errors."""
    from flask import current_app
    current_app.logger.error(message, exc_info=error)
```

### Step 2: Enable in app/__init__.py

```python
from app.logging_config import setup_logging

def create_app(config_name='development'):
    # ... existing code ...
    
    app = Flask(__name__)
    
    setup_logging(app)
    
    # ... rest of function ...
```

### Step 3: Use in Routes

Update `app/auth.py`:

```python
from app.logging_config import log_user_action, log_error

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # ... existing code ...
    
    if user and user.check_password(form.password.data):
        session['user_id'] = user.id
        log_user_action(user.id, 'login_success')  # Add this
        return redirect(url_for('main.dashboard'))
    else:
        log_user_action(None, 'login_failed', {'username': form.username.data})  # Add this
        flash('Invalid username or password.', 'error')
```

### Step 4: Test Logging

```bash
# Check that logs are created
ls -la logs/

# View logs
cat logs/app.log | python -m json.tool | head -50
```

### For Production: Send Logs to Cloud

Add to `app/logging_config.py`:

```python
def setup_sentry_logging(app):
    """Setup Sentry for error tracking and logging."""
    import sentry_sdk
    from sentry_sdk.integrations.flask import FlaskIntegration
    
    sentry_dsn = os.environ.get('SENTRY_DSN')
    if sentry_dsn:
        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[FlaskIntegration()],
            traces_sample_rate=0.1,
            environment=app.config.get('ENV')
        )
```

Call in create_app():
```python
if app.config.get('PRODUCTION'):
    setup_sentry_logging(app)
```

Then set `SENTRY_DSN` in your `.env` file to enable automatic error tracking.

---

## Part 4: Testing Your Hardening

### Run Tests

```bash
# All tests should still pass
pytest tests/ -v

# Check coverage
pytest tests/ --cov=app
```

### Manual Security Testing

```bash
# 1. Check security headers
curl -I http://localhost:5000/ | grep -E 'X-Frame|X-Content|CSP'

# 2. Test rate limiting
for i in {1..6}; do
  curl -s -X POST http://localhost:5000/login \
    -d "username=test&password=test" \
    -w "Status: %{http_code}\n"
done
# Should see 429 (Too Many Requests) on attempt 6

# 3. Check logging output
tail -f logs/app.log | python -m json.tool
```

### Automated Testing

Add to `tests/test_security.py`:

```python
import json
import pytest


class TestSecurity:
    """Test security hardening."""
    
    def test_security_headers_present(self, client):
        """Test that security headers are present."""
        resp = client.get('/')
        assert 'X-Frame-Options' in resp.headers
        assert 'X-Content-Type-Options' in resp.headers
        assert 'Content-Security-Policy' in resp.headers
    
    def test_rate_limiting_on_login(self, client):
        """Test rate limiting on login endpoint."""
        for i in range(5):
            resp = client.post('/login', data={
                'username': 'testuser',
                'password': 'wrong'
            })
            # First 5 should return 200 (form shown)
            assert resp.status_code == 200
        
        # 6th should be rate limited
        resp = client.post('/login', data={
            'username': 'testuser',
            'password': 'wrong'
        })
        assert resp.status_code == 429  # Too Many Requests
```

Run:
```bash
pytest tests/test_security.py -v
```

---

## Part 5: Production Configuration

Update `.env.example`:

```bash
# Security
PRODUCTION=False
LOG_LEVEL=INFO
SENTRY_DSN=https://xxxxx@sentry.io/xxxxx

# Rate Limiting
RATELIMIT_STORAGE_URL=redis://localhost:6379
```

For production deployment, set:
```bash
PRODUCTION=True
LOG_LEVEL=INFO
SENTRY_DSN=<your-sentry-project-dsn>
RATELIMIT_STORAGE_URL=redis://redis:6379
```

---

## Part 6: Monitor in Production

### CloudWatch (AWS)
```bash
# View application logs
aws logs tail /aws/ecs/notesapp --follow
```

### Heroku
```bash
heroku logs --tail
```

### DigitalOcean
```bash
docker logs notesapp-web --follow
```

### Sentry (Error Tracking)
1. Create free account at sentry.io
2. Create project for Flask
3. Add DSN to .env
4. All errors automatically tracked

---

## Checklist: Phase 2 Complete

- [ ] Rate limiting added to auth routes
- [ ] Security headers configured
- [ ] Logging setup with JSON format
- [ ] Tests pass (pytest tests/ -v)
- [ ] Local logging works (check logs/app.log)
- [ ] .env.example updated
- [ ] Security tests pass (test_security.py)

---

## Impact Summary

**Before Phase 2:**
- Basic Flask app with core functionality
- Minimal security measures
- No audit trail

**After Phase 2:**
- Brute-force attack protection
- XSS/clickjacking prevention
- Structured, auditable logging
- Professional error tracking
- Ready for enterprise customers

**Ready to move to Phase 3 (S3, CDN, advanced caching)?** See next document.
