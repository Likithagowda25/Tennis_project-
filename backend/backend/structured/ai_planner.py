import json
import re
import ollama

from backend.structured.validator import (
    normalize_surface,
    normalize_opponent_level
)

from backend.structured.schema_helper import (
    build_schema_context
)


# ----------------------------
# VALIDATE QUERY
# ----------------------------
def validate_query(query, question):

    filters = query.get("filters", {})

    q = question.lower()

    # ----------------------------
    # SURFACE VALIDATION
    # ----------------------------
    if "surface" in filters:

        surface = filters["surface"]

        # LIST
        if isinstance(surface, list):

            cleaned = []

            for s in surface:

                normalized = normalize_surface(s)

                if normalized:
                    cleaned.append(normalized)

            filters["surface"] = list(set(cleaned))

        # STRING
        else:

            normalized = normalize_surface(surface)

            if normalized:
                filters["surface"] = normalized

            else:
                filters.pop("surface", None)

    # ----------------------------
    # TOP PLAYER VALIDATION
    # ----------------------------
    if "top" in q:

        normalized_level = normalize_opponent_level(q)

        if normalized_level:
            filters["opponent_level"] = normalized_level

    query["filters"] = filters

    return query


# ----------------------------
# GENERATE QUERY PLAN
# ----------------------------
def generate_query_plan(question):

    schema = build_schema_context()

    prompt = f"""
You are an AI analytics planner for tennis performance data.

Convert the user question into a structured JSON query.

AVAILABLE METRICS:
- total_matches
- wins
- losses
- win_rate

AVAILABLE GROUPINGS:
- surface
- opponent_name
- event_name
- opponent_level
- year

SCHEMA CONTEXT:
{json.dumps(schema, indent=2)}

RULES:
- Return ONLY valid JSON
- No explanation
- Rankings questions → dataset = rankings
- Ranking trend should NOT use group_by
- Comparison questions MUST use group_by
- compare hard vs clay → group_by = surface
- compare opponent levels → group_by = opponent_level
- best opponent → group_by opponent_name
- best tournament → group_by event_name
- Use sorting for "best" or "worst"
- If ranking trend question:
  return Date and singles_ranking columns

FORMAT:
{{
  "dataset": "matches",
  "filters": {{}},
  "metrics": [],
  "columns": [],
  "group_by": null,
  "sort_by": null,
  "sort_order": "desc",
  "limit": null
}}

QUESTION:
{question}
"""

    try:

        response = ollama.chat(
            model="mistral",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        content = (
            response["message"]["content"]
            .strip()
        )

        # CLEAN MARKDOWN
        content = (
            content
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        # EXTRACT JSON
        json_match = re.search(
            r"\{.*\}",
            content,
            re.DOTALL
        )

        if json_match:
            content = json_match.group()

        query = json.loads(content)

        # ----------------------------
        # DEFAULTS
        # ----------------------------
        query.setdefault(
            "dataset",
            "matches"
        )

        query.setdefault(
            "filters",
            {}
        )

        query.setdefault(
            "metrics",
            []
        )

        query.setdefault(
            "columns",
            []
        )

        query.setdefault(
            "group_by",
            None
        )

        query.setdefault(
            "sort_by",
            None
        )

        query.setdefault(
            "sort_order",
            "desc"
        )

        query.setdefault(
            "limit",
            None
        )

        # ----------------------------
        # VALIDATION
        # ----------------------------
        query = validate_query(
            query,
            question
        )

        return query

    except Exception as e:

        print(
            "\n❌ AI Planner Error:",
            e
        )

        return {
            "dataset": "matches",
            "filters": {},
            "metrics": [],
            "columns": [],
            "group_by": None,
            "sort_by": None,
            "sort_order": "desc",
            "limit": None
        }