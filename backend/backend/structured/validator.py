from difflib import get_close_matches


# ----------------------------
# VALID SURFACES
# ----------------------------
VALID_SURFACES = [
    "hard",
    "clay",
    "grass"
]


# ----------------------------
# VALID OPPONENT LEVELS
# ----------------------------
VALID_LEVELS = [
    "top_10",
    "top_50",
    "top_100"
]


# ----------------------------
# FIND CLOSEST MATCH
# ----------------------------
def find_closest_match(value, valid_values):

    matches = get_close_matches(
        value,
        valid_values,
        n=1,
        cutoff=0.5
    )

    if matches:
        return matches[0]

    return None


# ----------------------------
# NORMALIZE SURFACE
# ----------------------------
def normalize_surface(surface):

    if not surface:
        return None

    surface = surface.lower().strip()

    aliases = {
        "hard court": "hard",
        "hardground": "hard",
        "hard ground": "hard",

        "grass court": "grass",
        "glass": "grass",
        "gras": "grass",
        "grasss": "grass",

        "clay court": "clay",
        "clayy": "clay"
    }

    if surface in aliases:
        return aliases[surface]

    closest = find_closest_match(
        surface,
        VALID_SURFACES
    )

    return closest


# ----------------------------
# NORMALIZE OPPONENT LEVEL
# ----------------------------
def normalize_opponent_level(text):

    if not text:
        return None

    text = text.lower().strip()

    # EXTRACT NUMBER
    import re

    numbers = re.findall(r"\d+", text)

    if not numbers:
        return None

    number = int(numbers[0])

    # MAP TO NEAREST CATEGORY
    if number <= 10:
        return "top_10"

    elif number <= 50:
        return "top_50"

    elif number <= 100:
        return "top_100"

    return None