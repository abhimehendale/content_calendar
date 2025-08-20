# core/seed.py
from sqlmodel import select
from .db import get_session, init_db
from .models import Industry, Audience

DEFAULT_INDUSTRIES = ["wedding", "construction", "interiors", "fitness", "salon"]
DEFAULT_AUDIENCES = ["newly engaged couples", "homeowners", "young professionals", "parents"]

def seed_taxonomies() -> None:
    # Make sure tables exist
    init_db()

    with get_session() as s:
        for name in DEFAULT_INDUSTRIES:
            if not s.exec(select(Industry).where(Industry.name == name)).first():
                s.add(Industry(name=name))
        for name in DEFAULT_AUDIENCES:
            if not s.exec(select(Audience).where(Audience.name == name)).first():
                s.add(Audience(name=name))
        s.commit()
