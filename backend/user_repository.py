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
