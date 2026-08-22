import json
from datetime import datetime, timezone
from uuid import uuid4

from backend.database import get_database_connection


def save_tenant_search(user_id: int, search_data: dict):
    search_id = str(uuid4())
    created_at = datetime.now(timezone.utc).isoformat()

    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO tenant_search_history (
            search_id,
            user_id,
            created_at,
            search_data
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            search_id,
            user_id,
            created_at,
            json.dumps(search_data)
        )
    )

    connection.commit()
    connection.close()

def get_tenant_search_history(user_id: int):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT search_id, created_at, search_data
        FROM tenant_search_history
        WHERE user_id = ?
        ORDER BY created_at
        """,
        (user_id,)

    )
    rows = cursor.fetchall()
    connection.close()

    search_history = []

    for row in rows:
        search_data = json.loads(row["search_data"])

        search_history.append(
            {
                "search_id": row["search_id"],
                "created_at": row["created_at"],
                **search_data
            }
        )

    return search_history

def delete_tenant_search(user_id: int, search_id: str):
    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM tenant_search_history
        WHERE user_id = ?
        AND search_id = ?
        """,
        (
            user_id,
            search_id
        )
    )

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted
