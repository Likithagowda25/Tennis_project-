def build_query(intent, question, df):

    q = question.lower()
    print("INTENT:", intent)

    filters = {}

    # ----------------------------
    # MATCH TYPE FILTER
    # ----------------------------
    if "singles" in q or "single" in q:
        filters["match_type"] = "S"

    elif "doubles" in q or "double" in q:
        filters["match_type"] = "D"

    # ----------------------------
    # COMMON SURFACE FILTER
    # ----------------------------
    available_surfaces = [
        "hard",
        "clay",
        "grass"
    ]

    for surface in available_surfaces:
        if surface in q:
            filters["surface"] = surface

    # ----------------------------
    # SURFACE COUNT
    # ----------------------------
    if (
        "how many surfaces" in q
        or "number of surfaces" in q
        or "total number of surfaces" in q
    ):
        return {
            "filters": {},
            "metrics": [],
            "group_by": "surface",
            "sort_by": "surface",
            "sort_order": "asc"
        }

    # ----------------------------
    # YEAR FILTER
    # ----------------------------
    if "2025" in q:
        filters["year"] = 2025

    if "2024" in q:
        filters["year"] = 2024

    # ----------------------------
    # SURFACE ANALYSIS
    # ----------------------------
    if intent == "surface_analysis":

        if (
            "best" in q
            or "worst" in q
            or "all surface" in q
            or "all surfaces" in q
        ):

            return {
                "filters": {},
                "metrics": [],
                "group_by": "surface",
                "sort_by": "win_rate",
                "sort_order": (
                    "asc"
                    if "worst" in q
                    else "desc"
                )
            }

        return {
            "filters": filters,
            "metrics": [
                "total_matches",
                "wins",
                "losses",
                "win_rate"
            ],
            "group_by": None
        }

    # ----------------------------
    # TOP PLAYER ANALYSIS
    # ----------------------------
    if intent == "top_player_analysis":

        from backend.structured.validator import (
            normalize_opponent_level
        )

        level = normalize_opponent_level(q)

        if level:

            return {
                "filters": {
                    "opponent_level": level
                },
                "metrics": [
                    "wins",
                    "losses",
                    "win_rate"
                ],
                "group_by": None
            }

    # ----------------------------
    # OPPONENT ANALYSIS
    # ----------------------------
    if intent == "opponent_analysis":

        opponent_names = (
            df["opponent_name"]
            .dropna()
            .astype(str)
            .str.lower()
            .unique()
            .tolist()
        )

        cleaned_question = q

        remove_phrases = [
            "what is the performance against",
            "what are the match statistics against",
            "how did the player perform against",
            "show matches against",
            "matches against",
            "match statistics against",
            "statistics against",
            "performance against",
            "against",
            "matches vs",
            "matches",
            "match",
            "performance",
            "statistics",
            "stats",
            "what",
            "is",
            "the",
            "are",
            "show",
            "how",
            "did",
            "player",
            "perform",
            "vs",
            "?",
            ".",
        ]

        for phrase in remove_phrases:
            cleaned_question = cleaned_question.replace(phrase, " ")

        cleaned_question = " ".join(cleaned_question.split())

        # ----------------------------
        # PARTIAL FIRST-NAME QUERY
        # ----------------------------
        if len(cleaned_question.split()) == 1:

            possible_matches = [
                opponent
                for opponent in opponent_names
                if cleaned_question in opponent
            ]

            if len(possible_matches) > 1:

                return {
                    "error": "multiple_opponents",
                    "matches": [
                        name.title()
                        for name in possible_matches[:8]
                    ]
                }

            if len(possible_matches) == 1:

                filters["opponent_name"] = possible_matches[0]

                return {
                    "filters": filters,
                    "metrics": [
                        "total_matches",
                        "wins",
                        "losses",
                        "win_rate"
                    ],
                    "group_by": None
                }

        # ----------------------------
        # FULL / SUBSTRING MATCH
        # ----------------------------
        full_matches = [
            opponent
            for opponent in opponent_names
            if cleaned_question
            and cleaned_question in opponent
        ]

        if len(full_matches) == 1:

            filters["opponent_name"] = full_matches[0]

            return {
                "filters": filters,
                "metrics": [
                    "total_matches",
                    "wins",
                    "losses",
                    "win_rate"
                ],
                "group_by": None
            }

        if len(full_matches) > 1:

            return {
                "error": "multiple_opponents",
                "matches": [
                    name.title()
                    for name in full_matches[:8]
                ]
            }

        # ----------------------------
        # WORD MATCH FALLBACK
        # ----------------------------
        query_words = cleaned_question.split()

        matched_opponents = []

        for opponent in opponent_names:

            opponent_words = opponent.split()

            if all(
                word in opponent_words
                for word in query_words
            ):
                matched_opponents.append(opponent)

        if len(matched_opponents) == 1:

            filters["opponent_name"] = matched_opponents[0]

            return {
                "filters": filters,
                "metrics": [
                    "total_matches",
                    "wins",
                    "losses",
                    "win_rate"
                ],
                "group_by": None
            }

        if len(matched_opponents) > 1:

            return {
                "error": "multiple_opponents",
                "matches": [
                    name.title()
                    for name in matched_opponents[:8]
                ]
            }

        return {
            "error": "no_opponent_found"
        }

    # ----------------------------
    # BEST / WORST OPPONENT
    # ----------------------------
    if intent == "best_worst_analysis":

        return {
            "filters": {},
            "metrics": [],
            "group_by": "opponent_name",
            "sort_by": "win_rate",
            "sort_order": (
                "asc"
                if "worst" in q
                else "desc"
            ),
            "limit": 5
        }

    # ----------------------------
    # COMPARISON ANALYSIS
    # ----------------------------
    if intent == "comparison_analysis":

        selected_surfaces = []

        surface_words = [
            "hard",
            "clay",
            "grass"
        ]

        cleaned_q = (
            q.replace(".", " ")
             .replace(",", " ")
             .replace("?", " ")
             .replace("vs", " ")
             .replace("versus", " ")
        )

        for surface in surface_words:
            if surface in cleaned_q:
                selected_surfaces.append(surface)

        if len(selected_surfaces) < 2:
            return {
                "error": "comparison_requires_two"
            }

        return {
            "filters": {
                "surface": selected_surfaces
            },
            "metrics": [],
            "group_by": "surface",
            "sort_by": "win_rate",
            "sort_order": "desc"
        }
    # ----------------------------
    # PLAYER COUNT ANALYSIS
    # ----------------------------
    if intent == "player_count_analysis":

        return {
            "filters": {},
            "metrics": [],
            "columns": ["opponent_name"],
            "group_by": None
        }
    # ----------------------------
    # RANKING ANALYSIS
    # ----------------------------
    if intent == "ranking_analysis":

        ranking_type = "summary"

        if "best" in q:
            ranking_type = "best"

        elif "latest" in q or "current" in q:
            ranking_type = "latest"

        elif "trend" in q or "change" in q:
            ranking_type = "trend"

        elif "worst" in q:
            ranking_type = "worst"

        return {
            "dataset": "rankings",
            "ranking_type": ranking_type,
            "filters": {},
            "metrics": [],
            "group_by": None
        }

    # ----------------------------
    # TOURNAMENT ANALYSIS
    # ----------------------------
    if intent == "tournament_analysis":

        event_names = (
            df["event_name"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        question_clean = (
            q.replace("what was the", "")
             .replace("show", "")
             .replace("matches", "")
             .replace("performance", "")
             .replace(" at ", " ")
             .replace("tournament", "")
             .replace("event", "")
             .replace("?", "")
             .replace(".", "")
             .strip()
        )

        question_words = question_clean.split()

        best_event = None
        best_match_count = 0

        for event in event_names:

            event_lower = event.lower()

            match_count = sum(
                1 for word in question_words
                if word in event_lower
            )

            if match_count > best_match_count:

                best_match_count = match_count
                best_event = event

        if best_event and best_match_count >= 1:

            filters["event_name"] = best_event

        if (
            "event_name" not in filters
            and (
                "open" in q
                or "wimbledon" in q
                or "finals" in q
                or "cup" in q
                or "challenger" in q
            )
        ):

            return {
                "error": "tournament_not_found"
            }

        if "event_name" in filters:

            return {
                "filters": filters,
                "metrics": [
                    "wins",
                    "losses",
                    "win_rate"
                ],
                "group_by": None
            }

        return {
            "filters": {},
            "metrics": [],
            "group_by": "event_name",
            "sort_by": "win_rate",
            "sort_order": "desc",
            "limit": 5
        }

    # ----------------------------
    # WIN RATE ANALYSIS
    # ----------------------------
    if intent == "win_rate_analysis":

        return {
            "filters": filters,
            "metrics": [
                "wins",
                "losses",
                "win_rate"
            ],
            "group_by": None
        }

    # ----------------------------
    # DEFAULT
    # ----------------------------
    return {
       "error": "unsupported_question"
    }