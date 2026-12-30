from contextlib import contextmanager

from app.db.session import session_manager

@contextmanager
def get_db():
    db=session_manager()
    try:
        yield db
    finally:
        db.close()
