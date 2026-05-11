# Contributing to NotesHub

Thank you for your interest in contributing to NotesHub! This document provides guidelines and instructions for contributing.

## Code of Conduct

We are committed to providing a welcoming and inclusive environment. All contributors are expected to:
- Be respectful and constructive in all interactions
- Value diverse perspectives and experiences
- Report unacceptable behavior to [conduct@notesapp.com](mailto:conduct@notesapp.com)

## Getting Started

### 1. Fork and Clone

```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/notesapp.git
cd notesapp
git remote add upstream https://github.com/yourorg/notesapp.git
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
pip install -e .

# Setup pre-commit hooks (optional but recommended)
pip install pre-commit
pre-commit install
```

### 3. Create a Branch

```bash
# Update main
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name
# or for bug fixes:
git checkout -b bugfix/issue-description
```

## Development Workflow

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov=models --cov=forms

# Run specific test file
pytest tests/test_auth.py -v

# Run with markers
pytest tests/ -m unit -v
```

### Code Quality

Before committing, ensure your code passes:

```bash
# Format code
black app models forms config tests/

# Lint
flake8 app models forms config tests/

# Type checking
mypy app --ignore-missing-imports

# Security check
bandit -r app/ -f txt
```

Or use all at once:

```bash
make lint  # if Makefile is available
```

### Running Locally

```bash
# Using Flask development server
flask run
# Visit: http://localhost:5000

# Using Docker Compose
docker-compose up -d
```

## Making Changes

### Best Practices

1. **One feature per branch**: Keep branches focused on a single issue or feature.
2. **Write tests**: Add tests for new features and bug fixes.
3. **Update docs**: Update README, docstrings, and comments as needed.
4. **Commit messages**: Use clear, descriptive commit messages.

### Commit Message Format

```
[TYPE] Brief description (50 chars max)

Detailed explanation if needed (wrap at 72 chars).
Multiple paragraphs are okay.

Fixes #123
Related to #456
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Examples:
```
feat: Add user rating system for notes
fix: Correct download count increment on file access
docs: Update deployment guide for AWS
test: Add integration tests for explore page
```

## Submitting a Pull Request

### Before Submitting

- [ ] Tests pass: `pytest tests/ -v`
- [ ] Code is formatted: `black .`
- [ ] Linter passes: `flake8`
- [ ] No security issues: `bandit -r app/`
- [ ] Documentation updated
- [ ] Branch is up to date with `main`: `git rebase upstream/main`

### Creating the PR

1. **Push your branch**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request**
   - Go to https://github.com/yourorg/notesapp/pulls
   - Click "New Pull Request"
   - Select your branch
   - Fill out the PR template (if available)

3. **PR Description should include**
   - Brief description of changes
   - Why the change is needed
   - How to test the changes
   - Any breaking changes
   - Fixes or relates to #IssueNumber

### Example PR Description

```markdown
## Description
Add 5-star rating system for public notes to improve content discoverability.

## Changes
- Add `Rating` model with user and note relationships
- Add `RatingForm` for star selection
- Add `/notes/<id>/rate` POST endpoint
- Update note detail template to display average rating
- Add rating tests in `test_notes.py`

## Testing
- Manual: Upload note, rate it 1-5 stars, verify count updates
- Auto: `pytest tests/test_notes.py::TestNotes::test_note_rating -v`

## Fixes #123
```

## Code Review Process

1. **Automated Checks**
   - CI/CD pipeline runs tests, linting, security scans
   - Coverage report is generated
   - All checks must pass

2. **Manual Review**
   - Project maintainers review code
   - Feedback is provided in comments
   - Changes may be requested

3. **Approval & Merge**
   - At least one approval required
   - Squash and merge preferred (to keep history clean)

## Issue Guidelines

### Reporting Bugs

Use this template:

```markdown
## Bug Description
Clear and concise description of the bug.

## Steps to Reproduce
1. Go to '...'
2. Click on '...'
3. See error '...'

## Expected Behavior
What should happen instead?

## Actual Behavior
What actually happens?

## Environment
- Browser: Chrome 120
- OS: Ubuntu 22.04
- Python: 3.11
- Flask version: 2.3

## Screenshots
(if applicable)
```

### Feature Requests

Use this template:

```markdown
## Feature Description
Clear description of the feature.

## Motivation
Why is this feature needed?

## Proposed Solution
How would you implement this?

## Alternatives Considered
Other solutions or features?

## Additional Context
Any other relevant info?
```

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def rate_note(note_id):
    """Submit or update a rating for a note.
    
    Args:
        note_id: The ID of the note to rate.
        
    Returns:
        Redirect response to note detail page.
        
    Raises:
        404: If note does not exist.
        403: If user is not authenticated.
    """
```

### File Structure

```
yourfeature/
├── __init__.py
├── models.py          # Database models
├── forms.py           # WTForms
├── routes.py          # Flask routes
└── tests/
    ├── test_models.py
    ├── test_forms.py
    └── test_routes.py
```

## Performance Considerations

- Use database indexes for frequently queried columns
- Optimize N+1 queries with eager loading
- Minimize database transactions
- Cache expensive operations
- Profile code with `cProfile` before and after changes

## Security Considerations

- Validate all user input
- Escape HTML output to prevent XSS
- Use parameterized queries to prevent SQL injection
- Check authentication and authorization on sensitive endpoints
- Never log passwords or sensitive data
- Use HTTPS in production

## Releasing

(For maintainers only)

```bash
# Update version in setup.py or package.json
# Update CHANGELOG.md
# Create tag
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin main --tags

# Build and publish
python setup.py sdist bdist_wheel
twine upload dist/*
```

## Getting Help

- **Questions**: Open an issue with label `question`
- **Discussions**: Use GitHub Discussions
- **Chat**: [Slack/Discord link if available]
- **Email**: [support@notesapp.com](mailto:support@notesapp.com)

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT).

---

Thank you for contributing to NotesHub! 🚀
