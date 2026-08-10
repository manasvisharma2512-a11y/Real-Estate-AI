from pathlib import Path
import json
from datetime import datetime, timezone
from uuid import uuid4

TENANT_SEARCH_HISTORY_FILE = Path("data/tenant_search_history.json")


def save_tenant_search(search_data: dict):
    TENANT_SEARCH_HISTORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if TENANT_SEARCH_HISTORY_FILE.exists():
        with TENANT_SEARCH_HISTORY_FILE.open(
            "r",
            encoding="utf-8"
        ) as input_file:
            search_history = json.load(input_file)
    else:
        search_history = []
    search_data = {
        "search_id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        **search_data,
    }
    search_history.append(search_data)

    json_text = json.dumps(
        search_history,
        indent=2
    )

    TENANT_SEARCH_HISTORY_FILE.write_text(
        json_text,
        encoding="utf-8"
    )


def get_tenant_search_history():
    if not TENANT_SEARCH_HISTORY_FILE.exists():
        return []

    json_text = TENANT_SEARCH_HISTORY_FILE.read_text(
        encoding="utf-8"
    )

    return json.loads(json_text)
def delete_tenant_search(search_id: str):
    search_history = get_tenant_search_history()

    updated_history = [
        search
        for search in search_history
        if search.get("search_id") != search_id
    ]

    if len(updated_history) == len(search_history):
        return False

    json_text = json.dumps(
        updated_history,
        indent=2
    )

    TENANT_SEARCH_HISTORY_FILE.write_text(
        json_text,
        encoding="utf-8"
    )

    return True