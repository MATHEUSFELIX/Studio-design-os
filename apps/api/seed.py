"""Seed script — run with: python seed.py"""
import asyncio
import uuid
from datetime import datetime, timezone
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Fixed UUIDs for reproducibility
BRAND_ASOS = uuid.UUID("00000000-0000-0000-0000-000000000001")
BRAND_TENDAM = uuid.UUID("00000000-0000-0000-0000-000000000002")
BRAND_TEST = uuid.UUID("00000000-0000-0000-0000-000000000003")

USER_DESIGNER = uuid.UUID("00000000-0000-0000-0001-000000000001")
USER_PM = uuid.UUID("00000000-0000-0000-0001-000000000002")
USER_ADMIN = uuid.UUID("00000000-0000-0000-0001-000000000003")


async def seed():
    from app.database import async_session, engine, Base
    from app.models import Brand, User, Design, DesignAttribute

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # Brands
        brands = [
            Brand(brand_id=BRAND_ASOS, brand_name="ASOS", slug="asos", positioning="fast-fashion"),
            Brand(brand_id=BRAND_TENDAM, brand_name="Tendam", slug="tendam", positioning="mid-market"),
            Brand(brand_id=BRAND_TEST, brand_name="Test Studio", slug="test-studio", positioning="premium"),
        ]
        for b in brands:
            db.add(b)

        # Users
        password = pwd_context.hash("demo123")
        users = [
            User(user_id=USER_DESIGNER, brand_id=BRAND_TEST, user_name="Demo Designer",
                 email="designer@demo.com", password_hash=password, role="designer"),
            User(user_id=USER_PM, brand_id=BRAND_TEST, user_name="Demo PM",
                 email="pm@demo.com", password_hash=password, role="product_manager"),
            User(user_id=USER_ADMIN, brand_id=BRAND_TEST, user_name="Demo Admin",
                 email="admin@demo.com", password_hash=password, role="admin"),
        ]
        for u in users:
            db.add(u)

        # Sample designs
        categories = ["dresses", "tops", "bottoms", "outerwear", "accessories"]
        silhuetas = ["A-line", "fitted", "straight", "oversized", "wrap"]
        tecidos = ["silk", "cotton", "wool", "polyester", "denim"]
        cores = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6",
                 "#1abc9c", "#e67e22", "#34495e", "#c0392b", "#2980b9"]

        for i in range(10):
            design_id = uuid.uuid4()
            design = Design(
                design_id=design_id,
                brand_id=BRAND_TEST,
                designer_id=USER_DESIGNER,
                sketch_url=f"sketches/test/{design_id}/sample.png",
                sketch_upload_date=datetime.now(timezone.utc),
                status="sketch",
                metadata_json={"user_notes": f"Sample design #{i + 1}"},
            )
            db.add(design)

            attr = DesignAttribute(
                design_id=design_id,
                categoria=categories[i % len(categories)],
                silhueta=silhuetas[i % len(silhuetas)],
                tecido_primario=tecidos[i % len(tecidos)],
                cor_hex=cores[i % len(cores)],
                cor_familia=["red", "blue", "green", "orange", "purple"][i % 5],
                sazonalidade=["spring/summer", "fall/winter", "all-year"][i % 3],
                ocasiao=["casual", "formal"] if i % 2 == 0 else ["evening"],
                faixa_preco_min=100 + i * 20,
                faixa_preco_max=200 + i * 30,
            )
            db.add(attr)

        await db.commit()
        print("Seed data inserted successfully!")
        print("Login credentials: email=designer@demo.com / admin@demo.com, password=demo123")


if __name__ == "__main__":
    asyncio.run(seed())
