from main import app, db
from sqlalchemy import inspect, text

def ensure_party_columns():
    with app.app_context():
        inspector = inspect(db.engine)
        if 'party' not in inspector.get_table_names():
            print("Table 'party' does not exist. Run init_db.py first or recreate the database.")
            return

        columns = [col['name'] for col in inspector.get_columns('party')]
        alter_needed = False

        if 'candidate_name' not in columns:
            print("Adding column 'candidate_name' to 'party' table...")
            try:
                db.engine.execute(text("ALTER TABLE party ADD COLUMN candidate_name VARCHAR(200) NULL"))
                alter_needed = True
            except Exception as e:
                print('Failed to add candidate_name:', e)

        if 'symbol_url' not in columns:
            print("Adding column 'symbol_url' to 'party' table...")
            try:
                db.engine.execute(text("ALTER TABLE party ADD COLUMN symbol_url VARCHAR(500) NULL"))
                alter_needed = True
            except Exception as e:
                print('Failed to add symbol_url:', e)

        if not alter_needed:
            print('No changes required; columns already exist.')
        else:
            print('Migration complete.')

if __name__ == '__main__':
    ensure_party_columns()
