import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_DIR = BASE_DIR / "data" / "structured"
OUTPUT_DIR = BASE_DIR / "outputs" / "structured"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    file_path = INPUT_DIR / "match-data-example.csv"
    df = pd.read_csv(file_path)
    return df


def clean_missing_values(df):
    df = df.replace("Not available", pd.NA)
    return df


def fix_dates(df):
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True)
    df["tournament_start_date"] = pd.to_datetime(df["tournament_start_date"], errors="coerce", dayfirst=True)
    df["tournament_end_date"] = pd.to_datetime(df["tournament_end_date"], errors="coerce", dayfirst=True)
    return df

def standardize_values(df):
    df["surface_c"] = df["surface_c"].astype(str).str.strip().str.lower()

    # Handle both cases: H / Hard / etc.
    df["surface_c"] = df["surface_c"].replace({
        "h": "hard",
        "hard": "hard",
        "g": "grass",
        "grass": "grass",
        "c": "clay",
        "clay": "clay"
    })

    df["win_loss_status"] = df["win_loss_status"].map({
        "W": "win",
        "L": "loss"
    })

    return df


def remove_unused_columns(df):
    columns_to_drop = [
        "discipline",
        "player_type_c",
        "event_player_type",
        
        "five_setter",
        "match_status",
        "result_status",
        "surface_category"
    ]

    df = df.drop(columns=[col for col in columns_to_drop if col in df.columns])
    return df


def create_new_columns(df):
    df["player_name"] = "MAIN_PLAYER"
    df["win_flag"] = df["win_loss_status"].apply(lambda x: 1 if x == "win" else 0)

    df["year"] = df["Date"].dt.year
    df["month"] = df["Date"].dt.month

    df["ranking_diff"] = df["player_singles_ranking"] - df["opp_singles_ranking"]

    def categorize(rank):
        if rank <= 10:
            return "top_10"
        elif rank <= 50:
            return "top_50"
        elif rank <= 100:
            return "top_100"
        else:
            return "others"

    df["opponent_level"] = df["opp_singles_ranking"].apply(categorize)

    return df


def rename_columns(df):
    df = df.rename(columns={
        "surface_c": "surface",
        "win_loss_status": "match_result",
        "opp_singles_ranking": "opponent_ranking",
        "player_singles_ranking": "player_ranking"
    })
    return df


def save_data(df):
    output_file = OUTPUT_DIR / "cleaned_match_data.csv"
    df.to_csv(output_file, index=False)
    print("\n✅ Cleaned file saved at:")
    print(output_file)


def main():
    df = load_data()

    df = clean_missing_values(df)
    df = fix_dates(df)
    df = standardize_values(df)
    df = remove_unused_columns(df)
    df = create_new_columns(df)
    df = rename_columns(df)

    save_data(df)


if __name__ == "__main__":
    main()