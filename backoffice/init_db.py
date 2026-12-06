"""Create the tables and the initial data. Running it again adds nothing.

The admin password comes from ADMIN_PASSWORD in .env and is stored only
as an Argon2id hash.
"""
import os
import sys

from db import Base, SessionLocal, engine
from models import Branch, Stock, User
from services.security import hash_password


def main():
    admin_password = os.getenv("ADMIN_PASSWORD")
    if not admin_password:
        sys.exit("Set ADMIN_PASSWORD in .env first")
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).first() is not None:
            print("Database already initialized.")
            return
        riyadh = Branch(name="Riyadh")
        jeddah = Branch(name="Jeddah")
        dammam = Branch(name="Dammam")
        db.add_all([
            riyadh, jeddah, dammam,
            User(username="admin", role="admin",
                 password_hash=hash_password(admin_password)),
            # Product API ids: 1 laptop, 3 monitor, 6 keyboard, 8 mouse.
            Stock(branch=riyadh, product_id=1, quantity=10),
            Stock(branch=riyadh, product_id=8, quantity=20),
            Stock(branch=riyadh, product_id=3, quantity=5),
            Stock(branch=jeddah, product_id=1, quantity=5),
            Stock(branch=jeddah, product_id=8, quantity=8),
            Stock(branch=jeddah, product_id=6, quantity=12),
            Stock(branch=dammam, product_id=8, quantity=15),
            Stock(branch=dammam, product_id=6, quantity=7),
            Stock(branch=dammam, product_id=3, quantity=10),
        ])
        db.commit()
    print("Database initialized: admin, 3 branches, sample stock.")


if __name__ == "__main__":
    main()
