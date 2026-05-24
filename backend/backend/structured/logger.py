import csv
import os
from datetime import datetime
from pathlib import Path


# ----------------------------
# LOG FILE PATH
# ----------------------------
BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
    .parent
    .parent
)

LOG_FILE = (
    BASE_DIR
    / "logs"
    / "chatbot_logs.csv"
)


# ----------------------------
# CREATE LOG FILE
# ----------------------------
def initialize_logger():

    os.makedirs(
        LOG_FILE.parent,
        exist_ok=True
    )

    if not LOG_FILE.exists():

        with open(
            LOG_FILE,
            mode="w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "timestamp",
                "question",
                "intent",
                "query",
                "response"
            ])


# ----------------------------
# WRITE LOG
# ----------------------------
def log_chat(
    question,
    intent,
    query,
    response
):

    initialize_logger()

    with open(
        LOG_FILE,
        mode="a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            datetime.now(),
            question,
            intent,
            str(query),
            response
        ])