from backend.structured.query_engine import (
    load_data,
    load_rankings_data
)

matches_df = load_data()

rankings_df = load_rankings_data()


# ----------------------------
# BUILD SCHEMA
# ----------------------------
def build_schema_context():

    schema = {}

    # MATCH DATA
    schema["matches"] = {}

    for col in matches_df.columns:

        sample_values = (
            matches_df[col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()[:10]
        )

        schema["matches"][col] = {
            "dtype": str(matches_df[col].dtype),
            "sample_values": sample_values
        }

    # RANKINGS
    schema["rankings"] = {}

    for col in rankings_df.columns:

        sample_values = (
            rankings_df[col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()[:10]
        )

        schema["rankings"][col] = {
            "dtype": str(rankings_df[col].dtype),
            "sample_values": sample_values
        }

    return schema