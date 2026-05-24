import pandas as pd


USE_OLLAMA = True
OLLAMA_MODEL = "mistral"
# OLLAMA_MODEL = "gemma3:1b"


def polish_with_ollama(question, factual_answer):

    if not USE_OLLAMA:
        return factual_answer

    try:
        from ollama import chat

        prompt = f"""
You are a tennis analytics assistant.

Rewrite the factual answer naturally for the user.

STRICT RULES:
- Use ONLY the factual answer provided.
- Do NOT use external tennis knowledge.
- Do NOT add new facts.
- Do NOT change any numbers.
- Do NOT invent examples.
- Keep the answer concise and clear.
- If the answer is about comparison, explain the comparison briefly.
- If the answer is about best/worst, focus only on the best/worst result.
- If the answer is about an opponent, mention the opponent clearly.
- If the answer is about a tournament, mention the tournament clearly.
- If the answer lists surfaces, keep the surface names and counts exactly.

User question:
{question}

Factual answer:
{factual_answer}
"""

        response = chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"].strip()

    except Exception:
        return factual_answer


def get_name_after_keyword(question, keyword):
    q = question.lower()

    if keyword not in q:
        return ""

    return (
        q.split(keyword)[-1]
        .replace("?", "")
        .replace(".", "")
        .strip()
        .title()
    )


def generate_response(question, metrics, data):

    q = question.lower()

    if data is None or data.empty:
        return polish_with_ollama(
            question,
            "No matching data was found for your question."
        )

    # ----------------------------
    # GROUPED ANALYSIS
    # ----------------------------
    if (
        "win_rate" in data.columns
        and len(data.columns) <= 6
    ):

        data = data.copy()

        data["win_rate_num"] = (
            data["win_rate"]
            .astype(str)
            .str.replace("%", "")
            .astype(float)
        )

        # ----------------------------
        # SURFACE GROUPED RESPONSE
        # ----------------------------
        if "surface" in data.columns:

            # Surface count questions
            if (
                "how many surfaces" in q
                or "number of surfaces" in q
                or "total number of surfaces" in q
            ):

                surfaces = (
                    data["surface"]
                    .dropna()
                    .astype(str)
                    .str.title()
                    .unique()
                    .tolist()
                )

                surfaces = sorted(surfaces)

                answer = (
                    f"There are {len(surfaces)} surfaces in the dataset: "
                    + ", ".join(surfaces)
                    + "."
                )

                return polish_with_ollama(question, answer)

            # Worst surface
            if "worst" in q:

                data = data.sort_values(
                    by="win_rate_num",
                    ascending=True
                )

                selected = data.iloc[0]

                answer = (
                    f"The weakest surface is {selected['surface'].title()}, "
                    f"with a win rate of {selected['win_rate']}."
                )

                return polish_with_ollama(question, answer)

            # Best surface
            if "best" in q:

                data = data.sort_values(
                    by="win_rate_num",
                    ascending=False
                )

                selected = data.iloc[0]

                answer = (
                    f"The best surface is {selected['surface'].title()}, "
                    f"with a win rate of {selected['win_rate']}."
                )

                return polish_with_ollama(question, answer)

            # General / comparison surface response
            data = data.sort_values(
                by="win_rate_num",
                ascending=False
            )

            if "compare" in q and len(data) == 2:

                first = data.iloc[0]
                second = data.iloc[1]

                answer = (
                    f"{first['surface'].title()} has the stronger performance "
                    f"with a {first['win_rate']} win rate, compared with "
                    f"{second['surface'].title()} at {second['win_rate']}."
                )

                return polish_with_ollama(question, answer)

            lines = []

            for _, row in data.iterrows():
                lines.append(
                    f"{row['surface'].title()}: {row['win_rate']} win rate"
                )

            answer = (
                "Surface comparison:\n"
                + "\n".join(f"• {line}" for line in lines)
            )

            return polish_with_ollama(question, answer)

        # ----------------------------
        # OPPONENT GROUPED RESPONSE
        # ----------------------------
        if "opponent_name" in data.columns:

            top_rows = data.head(5)

            lines = []

            for _, row in top_rows.iterrows():
                lines.append(
                    f"{row['opponent_name']}: {row['win_rate']} win rate"
                )

            answer = (
                "Opponent performance summary:\n"
                + "\n".join(f"• {line}" for line in lines)
            )

            return polish_with_ollama(question, answer)

        # ----------------------------
        # TOURNAMENT GROUPED RESPONSE
        # ----------------------------
        if "event_name" in data.columns:

            best = data.iloc[0]

            answer = (
                f"The best tournament performance was at {best['event_name']}, "
                f"with a win rate of {best['win_rate']}."
            )

            return polish_with_ollama(question, answer)

    # ----------------------------
    # METRICS RESPONSE
    # ----------------------------
    if metrics:

        wins = metrics.get("wins", 0)
        losses = metrics.get("losses", 0)
        win_rate = metrics.get("win_rate", "0%")

        opponent_name = get_name_after_keyword(question, "against")
        tournament_name = get_name_after_keyword(question, "at")

        if "singles" in q or "single" in q:
            match_type = "singles"
        elif "doubles" in q or "double" in q:
            match_type = "doubles"
        else:
            match_type = "overall"

        surface_name = ""

        if "hard" in q:
            surface_name = "hard"

        elif "clay" in q:
            surface_name = "clay"

        elif "grass" in q:
            surface_name = "grass"

        # Opponent-specific answer
        if opponent_name:

            answer = (
                f"Against {opponent_name}, the player recorded {wins} wins "
                f"and {losses} losses, with a win rate of {win_rate}."
            )

            return polish_with_ollama(question, answer)

        # Tournament-specific answer
        if tournament_name and (
            "tournament" in q
            or "challenger" in q
            or "wimbledon" in q
            or "open" in q
            or "cup" in q
        ):

            answer = (
                f"At {tournament_name}, the player recorded {wins} wins "
                f"and {losses} losses, with a win rate of {win_rate}."
            )

            return polish_with_ollama(question, answer)

        # Win-rate answer
        if "win rate" in q or "win percentage" in q:

            if surface_name:
                answer = (
                    f"The {match_type} win rate on {surface_name} courts is "
                    f"{win_rate}, based on {wins} wins and {losses} losses."
                )
            else:
                answer = (
                    f"The overall win rate is {win_rate}, based on "
                    f"{wins} wins and {losses} losses."
                )

            return polish_with_ollama(question, answer)

        # Wins/losses answer
        if "how many wins" in q or "wins and losses" in q:

            answer = (
                f"Across the selected matches, the player recorded "
                f"{wins} wins and {losses} losses."
            )

            return polish_with_ollama(question, answer)

        # Match statistics answer
        if "match statistics" in q or "match stats" in q:

            answer = (
                f"The match statistics show {wins} wins, {losses} losses, "
                f"and a win rate of {win_rate}."
            )

            return polish_with_ollama(question, answer)

        # General metrics answer
        answer = (
            f"The performance summary shows {wins} wins, {losses} losses, "
            f"and a win rate of {win_rate}."
        )

        return polish_with_ollama(question, answer)

    # ----------------------------
    # RANKING DATA
    # ----------------------------
    if "singles_ranking" in data.columns:

        ranking_data = data.copy()

        ranking_data["singles_ranking"] = (
            pd.to_numeric(
                ranking_data["singles_ranking"],
                errors="coerce"
            )
        )

        ranking_data = ranking_data.dropna(
            subset=["singles_ranking"]
        )

        if ranking_data.empty:
            return polish_with_ollama(
                question,
                "Ranking data is unavailable."
            )

        latest_ranking = ranking_data.iloc[0]["singles_ranking"]
        best_ranking = ranking_data["singles_ranking"].min()
        worst_ranking = ranking_data["singles_ranking"].max()

        if "best" in q:

            answer = (
                f"The best ranking achieved is {int(best_ranking)}."
            )

            return polish_with_ollama(question, answer)

        if (
            "current" in q
            or "latest" in q
            or "now" in q
        ):

            answer = (
                f"The current ATP ranking is {int(latest_ranking)}."
            )

            return polish_with_ollama(question, answer)

        if "worst" in q:

            answer = (
                f"The worst ranking in the dataset is {int(worst_ranking)}."
            )

            return polish_with_ollama(question, answer)

        if "trend" in q:

            first_ranking = ranking_data.iloc[-1]["singles_ranking"]

            if latest_ranking < first_ranking:
                trend = "improved"

            elif latest_ranking > first_ranking:
                trend = "declined"

            else:
                trend = "remained stable"

            answer = (
                f"The ranking started at {int(first_ranking)}, "
                f"currently stands at {int(latest_ranking)}, "
                f"reached a best ranking of {int(best_ranking)}, "
                f"and a worst ranking of {int(worst_ranking)}. "
                f"Overall, the ranking has {trend} over time."
            )

            return polish_with_ollama(question, answer)

        answer = (
            f"The current ATP ranking is {int(latest_ranking)}, "
            f"the best ranking achieved is {int(best_ranking)}, "
            f"and the worst ranking in the dataset is {int(worst_ranking)}."
        )

        return polish_with_ollama(question, answer)
    # ----------------------------
    # PLAYER COUNT RESPONSE
    # ----------------------------
    if (
        "total players" in q
        or "how many players" in q
        or "number of players" in q
        or "total opponents" in q
        or "how many opponents" in q
        or "number of opponents" in q
    ):

        unique_players = (
            data["opponent_name"]
            .dropna()
            .nunique()
        )

        answer = (
            f"There are {unique_players} unique opponents "
            f"in the dataset."
        )

        return polish_with_ollama(question, answer)
        # ----------------------------
    # FALLBACK
    # ----------------------------
    if "opponent_name" in data.columns:

        opponents = (
            data["opponent_name"]
            .dropna()
            .unique()
            .tolist()
        )

        opponents = opponents[:5]

        answer = (
            "Relevant opponents found: "
            + ", ".join(opponents)
        )

        return polish_with_ollama(question, answer)

    if "event_name" in data.columns:

        events = (
            data["event_name"]
            .dropna()
            .unique()
            .tolist()
        )

        events = events[:5]

        answer = (
            "Relevant tournaments found: "
            + ", ".join(events)
        )

        return polish_with_ollama(question, answer)

    return polish_with_ollama(
        question,
        "The query was processed successfully, but no structured summary was available."
    )