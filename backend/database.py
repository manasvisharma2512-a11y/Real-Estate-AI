import sqlite3
from pathlib import Path

DATABASE_FILE = Path("data/real_estate.db")


def get_database_connection():
    DATABASE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    connection = get_database_connection()
    cursor = connection.cursor()

    # Users table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )

    # Check existing favorites table
    cursor.execute(
        """
        PRAGMA table_info(favorites)
        """
    )

    favorite_columns = [
        row["name"]
        for row in cursor.fetchall()
    ]

    if favorite_columns and "user_id" not in favorite_columns:
        cursor.execute(
            """
            DROP TABLE favorites
            """
        )

    # Create correct favorites table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS favorites (
            user_id INTEGER NOT NULL,
            property_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, property_id),
            FOREIGN KEY (user_id)
                REFERENCES users(user_id)
        )
        """
    )

    # Check existing tenant search history table
    cursor.execute(
        """
        PRAGMA table_info(tenant_search_history)
        """
    )

    history_columns = [
        row["name"]
        for row in cursor.fetchall()
    ]

    if history_columns and "user_id" not in history_columns:
        cursor.execute(
            """
            DROP TABLE tenant_search_history
            """
        )

    # Create correct tenant search history table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tenant_search_history (
            search_id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            search_data TEXT NOT NULL,
            FOREIGN KEY (user_id)
                REFERENCES users(user_id)
        )
        """
    )

    connection.commit()
    connection.close()