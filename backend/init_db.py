
from backend.app.database import Base, engine
from backend.app.models.information import Information

from sqlalchemy import text


def initialize_database():

    Base.metadata.create_all(bind=engine)

    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE public.information "
                "ENABLE ROW LEVEL SECURITY"
            )
        )

    print("Database tables created successfully")


if __name__ == "__main__":
    initialize_database()
