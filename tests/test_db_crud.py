from core.db import init_db, get_session
from core.models import ClientProfile
from sqlmodel import select


def test_create_client(tmp_path, monkeypatch):
# Use a temp DB by redirecting path
    from core import db as dbmod
    monkeypatch.setattr(dbmod, "DB_PATH", tmp_path / "test.db")
    dbmod.engine = dbmod.create_engine(f"sqlite:///{dbmod.DB_PATH}", connect_args={"check_same_thread": False})
    init_db()


    with get_session() as s:
        c = ClientProfile(name="Acme Co")
        s.add(c)
        s.commit()
        out = s.exec(select(ClientProfile).where(ClientProfile.name == "Acme Co")).first()
        assert out is not None