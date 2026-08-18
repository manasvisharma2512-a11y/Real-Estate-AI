import sqlite3

from backend.database import get_database_connection
def get_favorites(user_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT property_id
        FROM favorites
        WHERE user_id = ?
        ORDER BY property_id
        """,
        (user_id,)
    )

    rows = cursor.fetchall()
    connection.close()

    return [
        row["property_id"]
        for row in rows
    ]
def save_favorite(user_id: int, property_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO favorites (
                user_id,
                property_id
            )
            VALUES (?, ?)
            """,
            (
                user_id,
                property_id
            )
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()

def delete_favorite(user_id: int, property_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM favorites
        WHERE user_id = ?
        AND property_id = ?
        """,
        (
            user_id,
            property_id
        )
    )

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted
