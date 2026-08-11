from backend.database import get_database_connection


def create_user(email: str, password_hash: str):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO users (
            email,
            password_hash
        )
        VALUES (?, ?)
        """,
        (
            email,
            password_hash
        )
    )

    connection.commit()

    user_id = cursor.lastrowid

    connection.close()

    return user_id
def get_user_by_email(email: str):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT user_id, email, password_hash
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    return {
        "user_id": row["user_id"],
        "email": row["email"],
        "password_hash": row["password_hash"]
    }
