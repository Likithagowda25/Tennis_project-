import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_FILE = (
    BASE_DIR
    / "outputs"
    / "structured"
    / "cleaned_match_data.csv"
)

RANKINGS_FILE = (
    BASE_DIR
    / "data"
    / "structured"
    / "rankings.csv"
)


def load_data():
    return pd.read_csv(INPUT_FILE)


def load_rankings_data():
    return pd.read_csv(RANKINGS_FILE)


def normalize_value(column, value):

    if not isinstance(value, str):
        return value

    value = value.lower().strip()

    if column == "surface":

        mapping = {
            "hard court": "hard",
            "hard": "hard",
            "h": "hard",
            "clay court": "clay",
            "clay": "clay",
            "c": "clay",
            "grass court": "grass",
            "grass": "grass",
            "g": "grass",
        }

        return mapping.get(value, value)

    return value


def clean_filter_value(value):

    if value is None:
        return None

    if isinstance(value, str):

        if value.strip().lower() in [
            "",
            "none",
            "null",
            "unknown",
            "not available",
        ]:
            return None

    return value


def apply_filters(df, filters):

    for column, value in filters.items():

        value = clean_filter_value(value)

        if value is None:
            continue

        if column not in df.columns:
            continue

        if isinstance(value, list):

            values = [
                normalize_value(column, v)
                for v in value
            ]

            df = df[
                df[column]
                .astype(str)
                .str.lower()
                .isin([
                    str(v).lower()
                    for v in values
                ])
            ]

            continue

        value = normalize_value(column, value)

        df = df[
            df[column]
            .astype(str)
            .str.lower()
            .str.contains(
                str(value).lower(),
                na=False
            )
        ]

    return df


def calculate_metrics(df, metrics):

    results = {}

    for metric in metrics:

        if metric == "total_matches":

            results["total_matches"] = int(len(df))

        elif metric == "wins":

            results["wins"] = int(
                df["win_flag"].sum()
            )

        elif metric == "losses":

            results["losses"] = int(
                len(df) - df["win_flag"].sum()
            )

        elif metric == "win_rate":

            if len(df) > 0:

                win_rate = (
                    df["win_flag"].sum()
                    / len(df)
                ) * 100

                results["win_rate"] = (
                    f"{round(win_rate, 1)}%"
                )

            else:

                results["win_rate"] = "0%"

    return results


def apply_group_by(df, group_by):

    if not group_by:
        return None

    if isinstance(group_by, list):

        valid_columns = [
            col
            for col in group_by
            if col in df.columns
        ]

        if not valid_columns:
            return None

        group_by = valid_columns[0]

    elif group_by not in df.columns:

        return None

    rows = []

    for value, group in df.groupby(group_by):

        wins = group["win_flag"].sum()
        total = len(group)

        if total == 0:
            win_rate = "0%"
        else:
            win_rate = f"{round((wins / total) * 100, 1)}%"

        row = {
            group_by: value,
            "total_matches": int(total),
            "wins": int(wins),
            "losses": int(total - wins),
            "win_rate": win_rate,
        }

        rows.append(row)

    return pd.DataFrame(rows)


def execute_query(df, query):

    filters = query.get("filters", {})
    df = apply_filters(df, filters)

    group_by = query.get("group_by")

    if group_by:

        grouped_data = apply_group_by(df, group_by)

        if (
            grouped_data is not None
            and not grouped_data.empty
        ):

            sort_by = query.get("sort_by")

            if (
                sort_by
                and sort_by in grouped_data.columns
            ):

                if sort_by == "win_rate":

                    grouped_data["_win_rate_num"] = (
                        grouped_data["win_rate"]
                        .astype(str)
                        .str.replace("%", "")
                        .astype(float)
                    )

                    grouped_data = grouped_data.sort_values(
                        by="_win_rate_num",
                        ascending=(
                            query.get(
                                "sort_order",
                                "desc"
                            ) == "asc"
                        )
                    )

                    grouped_data = grouped_data.drop(
                        columns=["_win_rate_num"]
                    )

                else:

                    grouped_data = grouped_data.sort_values(
                        by=sort_by,
                        ascending=(
                            query.get(
                                "sort_order",
                                "desc"
                            ) == "asc"
                        )
                    )

            limit = query.get("limit")

            if limit:

                grouped_data = grouped_data.head(limit)

            return {"grouped": True}, grouped_data

    metrics = query.get("metrics", [])

    metrics_result = calculate_metrics(
        df,
        metrics
    )

    columns = query.get("columns", [])

    if columns:

        columns = [
            c for c in columns
            if c in df.columns
        ]

        data = df[columns]

    else:

        data = df.copy()

    sort_by = query.get("sort_by")

    if (
        sort_by
        and sort_by in data.columns
    ):

        ascending = (
            query.get(
                "sort_order",
                "desc"
            ) == "asc"
        )

        try:

            data["_sort_col"] = (
                data[sort_by]
                .astype(str)
                .str.replace("%", "")
                .astype(float)
            )

            data = data.sort_values(
                "_sort_col",
                ascending=ascending
            )

            data = data.drop(
                columns=["_sort_col"]
            )

        except Exception:

            data = data.sort_values(
                sort_by,
                ascending=ascending
            )

    limit = query.get("limit")

    if limit:

        data = data.head(limit)
    else:

        if (
            "singles_ranking" in data.columns
            or list(data.columns) == ["opponent_name"]
        ):

            data = data

        else:

            data = data.head(10)
    return metrics_result, data