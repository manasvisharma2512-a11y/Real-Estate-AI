from pathlib import Path
from typing import Optional

import chromadb
import pandas as pd
from sentence_transformers import SentenceTransformer


PROPERTIES_FILE_PATH = Path("data/properties.csv")
CHROMA_PATH = "data/chroma"

COLLECTION_NAME = "real_estate_properties"


embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

chroma_client = chromadb.PersistentClient(
    path=CHROMA_PATH
)

property_collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME
)


def build_property_text(property_data: dict) -> str:
    return (
        f"Property name: {property_data['property_name']}. "
        f"Property type: {property_data['property_type']}. "
        f"Location: {property_data['locality']}, "
        f"{property_data['city']}. "
        f"Monthly rent: ₹{property_data['monthly_rent']}. "
        f"Bedrooms: {property_data['bedrooms']}. "
        f"Bathrooms: {property_data['bathrooms']}. "
        f"Area: {property_data['area_sqft']} square feet. "
        f"Workplace distance: "
        f"{property_data['workplace_distance_km']} km. "
        f"Hospital distance: "
        f"{property_data['hospital_distance_km']} km. "
        f"Furnished: {property_data['furnished']}. "
        f"Parking: {property_data['parking']}. "
        f"Lift: {property_data['lift']}. "
        f"Wheelchair access: "
        f"{property_data['wheelchair_access']}. "
        f"Security: {property_data['security']}. "
        f"Power backup: {property_data['power_backup']}. "
        f"Gym: {property_data['gym']}. "
        f"Swimming pool: "
        f"{property_data['swimming_pool']}. "
        f"Balcony: {property_data['balcony']}. "
        f"Pet friendly: {property_data['pet_friendly']}."
    )


def index_properties():
    properties = pd.read_csv(PROPERTIES_FILE_PATH)

    ids = []
    documents = []
    metadatas = []

    for _, row in properties.iterrows():
        property_data = row.to_dict()

        property_id = str(
            int(property_data["property_id"])
        )

        document = build_property_text(
            property_data
        )

        metadata = {
            "property_id": int(
                property_data["property_id"]
            ),
            "property_name": str(
                property_data["property_name"]
            ),
            "property_type": str(
                property_data["property_type"]
            ),
            "city": str(
                property_data["city"]
            ),
            "locality": str(
                property_data["locality"]
            ),
            "monthly_rent": float(
                property_data["monthly_rent"]
            ),
            "bedrooms": int(
                property_data["bedrooms"]
            ),
            "furnished": bool(
                property_data["furnished"]
            ),
            "parking": bool(
                property_data["parking"]
            ),
            "lift": bool(
                property_data["lift"]
            ),
            "wheelchair_access": bool(
                property_data["wheelchair_access"]
            ),
        }

        ids.append(property_id)
        documents.append(document)
        metadatas.append(metadata)

    embeddings = embedding_model.encode(
        documents
    ).tolist()

    property_collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return {
        "message": "Properties indexed successfully",
        "properties_indexed": len(ids),
    }


def search_properties(
    query: str,
    number_of_results: int = 5,
):
    """
    Normal semantic RAG search.
    """

    query_embedding = embedding_model.encode(
        [query]
    ).tolist()

    results = property_collection.query(
        query_embeddings=query_embedding,
        n_results=number_of_results,
    )

    return _format_results(results)


def hybrid_search_properties(
    query: str,
    city: Optional[str] = None,
    maximum_budget: Optional[float] = None,
    bedrooms: Optional[int] = None,
    furnished_required: bool = False,
    parking_required: bool = False,
    lift_required: bool = False,
    wheelchair_access_required: bool = False,
    number_of_results: int = 5,
):
    """
    Hybrid search:

    1. Apply strict structured filters.
    2. Use vector similarity on the remaining properties.
    """

    properties = pd.read_csv(
        PROPERTIES_FILE_PATH
    )

    # -----------------------------
    # Structured filtering
    # -----------------------------

    if city:
        properties = properties[
            properties["city"].str.lower()
            == city.lower()
        ]

    if maximum_budget is not None:
        properties = properties[
            properties["monthly_rent"]
            <= maximum_budget
        ]

    if bedrooms is not None:
        properties = properties[
            properties["bedrooms"]
            >= bedrooms
        ]

    if furnished_required:
        properties = properties[
            properties["furnished"] == True
        ]

    if parking_required:
        properties = properties[
            properties["parking"] == True
        ]

    if lift_required:
        properties = properties[
            properties["lift"] == True
        ]

    if wheelchair_access_required:
        properties = properties[
            properties["wheelchair_access"]
            == True
        ]

    if properties.empty:
        return []

    # -----------------------------
    # Vector similarity
    # -----------------------------

    query_embedding = embedding_model.encode(
        [query]
    ).tolist()

    candidate_ids = [
        str(int(property_id))
        for property_id in properties["property_id"]
    ]

    number_of_results = min(
        number_of_results,
        len(candidate_ids),
    )

    results = property_collection.query(
        query_embeddings=query_embedding,
        n_results=number_of_results,
        where={
            "property_id": {
                "$in": [
                    int(property_id)
                    for property_id in candidate_ids
                ]
            }
        },
    )

    return _format_results(results)


def _format_results(results):
    retrieved_properties = []

    if (
        not results
        or not results.get("documents")
        or not results["documents"][0]
    ):
        return retrieved_properties

    documents = results["documents"][0]

    metadatas = (
        results.get("metadatas", [[]])[0]
    )

    distances = (
        results.get("distances", [[]])[0]
    )

    for index, document in enumerate(
        documents
    ):
        metadata = (
            metadatas[index]
            if index < len(metadatas)
            else {}
        )

        distance = (
            distances[index]
            if index < len(distances)
            else None
        )

        retrieved_properties.append(
            {
                "document": document,
                "metadata": metadata,
                "distance": distance,
            }
        )

    return retrieved_properties
