import json
import os

from dotenv import load_dotenv
from mistralai.client import Mistral

from backend.rag_service import hybrid_search_properties


load_dotenv()

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

if not MISTRAL_API_KEY:
    raise RuntimeError(
        "MISTRAL_API_KEY environment variable is not set"
    )


client = Mistral(
    api_key=MISTRAL_API_KEY
)


def _clean_json_response(response_text: str) -> str:
    """
    Remove Markdown code fences if the LLM
    accidentally returns them around JSON.
    """

    response_text = response_text.strip()

    if response_text.startswith("```json"):
        response_text = response_text[7:]

    elif response_text.startswith("```"):
        response_text = response_text[3:]

    if response_text.endswith("```"):
        response_text = response_text[:-3]

    return response_text.strip()


def parse_tenant_preferences(user_text: str):
    """
    Convert a natural-language housing request
    into structured search requirements.
    """

    prompt = f"""
You are an AI assistant for a real estate recommendation platform.

Convert the user's housing request into valid JSON.

Return ONLY JSON.
Do not include Markdown.
Do not include explanations.

Use exactly these fields:

city
monthly_budget
bedrooms
workplace_location
maximum_workplace_distance_km
preferred_hospital
maximum_hospital_distance_km
furnished_required
parking_required
lift_required
wheelchair_access_required
budget_mandatory
bedrooms_mandatory
parking_mandatory
lift_mandatory
furnished_mandatory
workplace_distance_mandatory
hospital_distance_mandatory

Rules:

1. Use null when the user does not specify a value.

2. For requirement fields such as:
   furnished_required,
   parking_required,
   lift_required,
   wheelchair_access_required

   return true only when the user actually requests them.

3. If the user clearly says things such as:
   "must have",
   "required",
   "definitely",
   "essential",
   "need"

   then the corresponding mandatory field should be true.

4. If the user gives a maximum budget such as:
   "under 30000"
   "below 30000"
   "maximum 30000"

   set monthly_budget to 30000.

5. Convert BHK to bedrooms.

   Example:
   2BHK = 2 bedrooms
   3BHK = 3 bedrooms

6. If Bengaluru or Bangalore is mentioned,
   use "Bengaluru" for city.

7. Boolean values must only be true or false.

User request:

{user_text}
"""

    response = client.chat.complete(
        model="mistral-small-latest",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    result_text = response.choices[0].message.content

    cleaned_text = _clean_json_response(
        str(result_text)
    )

    return json.loads(cleaned_text)


def answer_property_question(
    user_question: str,
    number_of_results: int = 5,
):
    """
    Complete hybrid RAG pipeline.

    1. Mistral extracts structured requirements.
    2. Structured filters remove unsuitable properties.
    3. ChromaDB ranks remaining properties semantically.
    4. Mistral generates a grounded response.
    """

    # Step 1: Understand user request
    preferences = parse_tenant_preferences(
        user_question
    )

    city = preferences.get("city")

    monthly_budget = preferences.get(
        "monthly_budget"
    )

    bedrooms = preferences.get(
        "bedrooms"
    )

    furnished_required = bool(
        preferences.get(
            "furnished_required",
            False,
        )
    )

    parking_required = bool(
        preferences.get(
            "parking_required",
            False,
        )
    )

    lift_required = bool(
        preferences.get(
            "lift_required",
            False,
        )
    )

    wheelchair_access_required = bool(
        preferences.get(
            "wheelchair_access_required",
            False,
        )
    )

    # Step 2: Hybrid retrieval
    retrieved_properties = hybrid_search_properties(
        query=user_question,
        city=city,
        maximum_budget=monthly_budget,
        bedrooms=bedrooms,
        furnished_required=furnished_required,
        parking_required=parking_required,
        lift_required=lift_required,
        wheelchair_access_required=wheelchair_access_required,
        number_of_results=number_of_results,
    )

    # Step 3: No exact result
    if not retrieved_properties:
        return {
            "answer": (
                "I could not find a property in the current "
                "demo database that matches all of your "
                "requirements. You could try increasing your "
                "budget or making one of the amenities optional."
            ),
            "parsed_preferences": preferences,
            "retrieved_properties": [],
        }

    # Step 4: Build RAG context
    context_parts = []

    for index, property_item in enumerate(
        retrieved_properties,
        start=1,
    ):
        context_parts.append(
            f"PROPERTY {index}\n"
            f"{property_item['document']}"
        )

    property_context = "\n\n".join(
        context_parts
    )

    # Step 5: Generate structured user-friendly answer
    prompt = f"""
You are a friendly AI Property Assistant.

Use only the supplied property information.

Return the best 2 or 3 matching properties.

For each property, use this structure:

Property Name

• Price: ₹... per month
• Type: ...
• Locality: ...
• Bedrooms: ...
• Bathrooms: ...
• Area: ... sq ft
• Furnished: Yes or No
• Parking: Yes or No
• Lift: Yes or No
• Wheelchair Access: Yes or No
• Gym: Yes or No
• Swimming Pool: Yes or No

• Why it matches: one short sentence.

Important rules:

- Keep every property clearly separated.
- Put the strongest match first.
- Use short bullet points.
- Highlight practical details such as price, lift,
  parking, furnishing and accessibility.
- Do not write long paragraphs.
- Do not use Markdown symbols such as **, *, ### or #.
- Do not invent any property information.
- Mention only information present in the supplied context.
- If a feature is unavailable, clearly say No.
- Mention only the best 2 or 3 properties.
- These are demo/sample listings.
- At the end, add one short sentence saying current
  availability is not verified.

USER REQUIREMENTS:

{json.dumps(preferences, indent=2)}

PROPERTY INFORMATION:

{property_context}

USER QUESTION:

{user_question}

Give a concise, friendly and easy-to-scan response.
"""

    response = client.chat.complete(
        model="mistral-small-latest",
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    answer = str(
        response.choices[0].message.content
    )

    return {
        "answer": answer,
        "parsed_preferences": preferences,
        "retrieved_properties": (
            retrieved_properties
        ),
    }