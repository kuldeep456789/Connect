from app import app
from extensions import db
from sqlalchemy import text

with app.app_context():
    print("Dropping all tables (CASCADE)...")
    try:
        db.session.execute(text("DROP SCHEMA public CASCADE;"))
        db.session.execute(text("CREATE SCHEMA public;"))
        db.session.commit()
        print("Schema reset successfully!")
    except Exception as e:
        print(f"Error: {e}")
        db.session.rollback()
