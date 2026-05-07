"""
NotesHub - A collaborative notes sharing platform for students
Main entry point of the application
"""

import os
from app import create_app

# Create application instance
app = create_app(os.environ.get('FLASK_ENV', 'development'))


@app.shell_context_processor
def make_shell_context():
    """Add database objects to shell context"""
    from models import db, User, Note, Tag, Comment
    return {'db': db, 'User': User, 'Note': Note, 'Tag': Tag, 'Comment': Comment}


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)