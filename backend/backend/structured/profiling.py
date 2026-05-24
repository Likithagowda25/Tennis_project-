import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
INPUT_DIR = BASE_DIR / "data" / "structured"


def load_data():
    match_file = INPUT_DIR / "match-data-example.csv"
    rankings_file = INPUT_DIR / "rankings.csv"

    match_df = pd.read_csv(match_file)
    rankings_df = pd.read_csv(rankings_file)

    return match_df, rankings_df


def profile_dataframe(df, name):
    print(f"\n===== {name} =====")

    print("\nShape:")
    print(df.shape)

    print("\nColumns:")
    print(list(df.columns))

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicates:")
    print(df.duplicated().sum())

    print("\nSample rows:")
    print(df.head())


def main():
    match_df, rankings_df = load_data()

    profile_dataframe(match_df, "MATCH DATA")
    profile_dataframe(rankings_df, "RANKINGS DATA")


if __name__ == "__main__":
    main()