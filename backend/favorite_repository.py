from backend.database import get_database_connection
import sqlite3

def get_favorites():
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT property_id
        FROM favorites
        ORDER BY property_id
        """
    )

    rows = cursor.fetchall()
    connection.close()

    return [
        row["property_id"]
        for row in rows
    ]


def save_favorite(property_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO favorites (property_id)
            VALUES (?)
            """,
            (property_id,)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def delete_favorite(property_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM favorites
        WHERE property_id = ?
        """,
        (property_id,)
    )

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted