from app.db.sqlite_client import get_session

def get_db():
    with get_session() as session:
        yield session
