import os

from sqlalchemy import create_engine, text

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg2://user:password@localhost:5432/market"
)


def drop_tables():
    engine = create_engine(DATABASE_URL)

    with engine.connect() as conn:
        print(
            "⚠️ Suppression des tables : realtime_ticks, historical_prices, assets ..."
        )
        conn.execute(
            text(
                """
            DROP TABLE IF EXISTS realtime_ticks, historical_prices, assets CASCADE;
        """
            )
        )
        conn.commit()
        print("✅ Tables supprimées avec succès !")


if __name__ == "__main__":
    confirmation = input(
        "⚠️ Cela va supprimer TOUTES les données. Taper 'oui' pour continuer : "
    )
    if confirmation.lower() == "oui":
        drop_tables()
    else:
        print("❌ Opération annulée.")
