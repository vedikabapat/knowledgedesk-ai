
from sqlalchemy import text
from app.core.database import engine

try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_user, current_database()")
        )

        row = result.fetchone()

        print("Database connection successful!")
        print("PostgreSQL User:", row[0])
        print("Database Name:", row[1])

except Exception as error:
    print("Database connection failed!")
    print(error)
