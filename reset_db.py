import os
from app import create_app
from models import db

app = create_app('development')

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')
BACKUP_PATH = DB_PATH + '.bak'

with app.app_context():
    # Backup existing DB file if present
    if os.path.exists(DB_PATH):
        print(f'Backing up existing database to {BACKUP_PATH}')
        try:
            if os.path.exists(BACKUP_PATH):
                os.remove(BACKUP_PATH)
            os.rename(DB_PATH, BACKUP_PATH)
        except Exception as e:
            print('Failed to backup existing database:', e)

    # Drop all and recreate schema
    try:
        db.drop_all()
    except Exception as e:
        print('drop_all failed (may be empty):', e)

    db.create_all()
    print('Database recreated successfully.')
