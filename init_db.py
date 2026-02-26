from app import create_app
from app.extensions import db

app = create_app()

def init_database():
    with app.app_context():
        db.create_all()
        print("✅ Database connected and tables created successfully")

if __name__ == "__main__":
    init_database()
