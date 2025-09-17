from models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager

import config

engine_login = config.engine

engine = create_engine(engine_login, echo=False)
Base.metadata.create_all(engine)

SessionMaker = sessionmaker(bind=engine)
ScopedSession = scoped_session(SessionMaker)

@contextmanager
def session_scope():
    session = ScopedSession()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()