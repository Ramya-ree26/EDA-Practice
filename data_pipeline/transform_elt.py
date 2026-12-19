from sqlalchemy import create_engine, text
from config import DB_CONFIG
import pandas as pd

def transform_elt():

    engine = create_engine(
        f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )

    query = """
    CREATE TABLE passengers_clean AS
    SELECT
        survived,
        pclass,

        CASE
            WHEN sex = 'male' THEN 0
            WHEN sex = 'female' THEN 1
            ELSE NULL
        END AS sex,

        COALESCE(
            age,
            (
                SELECT AVG(age)
                FROM (
                    SELECT age,
                    ROW_NUMBER() OVER (ORDER BY age) AS rn,
                    COUNT(*) OVER () AS total
                    FROM passengers_raw
                    WHERE age IS NOT NULL
                ) AS ranked
                WHERE rn IN (
                    FLOOR((total + 1) / 2),
                    FLOOR((total + 2) / 2)
                )
            )
        ) AS age,

        sibsp,
        parch,
        fare,

        COALESCE(
            embarked,
            (
                SELECT embarked
                FROM passengers_raw
                WHERE embarked IS NOT NULL
                GROUP BY embarked
                ORDER BY COUNT(*) DESC
                LIMIT 1
            )
        ) AS embarked,

        class,
        who,
        adult_male,
        alive,
        alone

    FROM passengers_raw;
    """

    with engine.begin() as connection:
        connection.execute(text("DROP TABLE IF EXISTS passengers_clean"))
        connection.execute(text(query))

    print("ELT transformation completed successfully!")

    engine.dispose()