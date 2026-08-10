from pathlib import Path
import json

FAVORITES_FILE = Path("data/favorites.json")


def get_favorites():
    if not FAVORITES_FILE.exists():
        return []

    json_text = FAVORITES_FILE.read_text(
        encoding="utf-8"
    )

    return json.loads(json_text)


def save_favorite(property_id: int):
    favorites = get_favorites()

    if property_id in favorites:
        return False

    favorites.append(property_id)

    FAVORITES_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    FAVORITES_FILE.write_text(
        json.dumps(favorites, indent=2),
        encoding="utf-8"
    )

    return True
def delete_favorite(property_id: int):
    favorites = get_favorites()

    if property_id not in favorites:
        return False

    favorites.remove(property_id)

    FAVORITES_FILE.write_text(
        json.dumps(favorites, indent=2),
        encoding="utf-8"
    )

    return True
