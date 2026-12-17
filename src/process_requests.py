
import csv
import time
from pathlib import Path

import pandas as pd

from storage import initialize_storage, get_request_table
from approval_engine import evaluate_request
from audit_logger import write_audit_log


BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "data" / "access_requests.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed_requests.csv"

BOOLEAN_FIELDS = [
    "ManagerApproved",
    "SecurityApproved",
    "MFAEnabled",
    "TrainingCompleted"
]


def process_requests():
    initialize_storage()

    table = get_request_table()
    results = []

    start_time = time.perf_counter()

    with open(INPUT_FILE, newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for request in reader:

            for field in BOOLEAN_FIELDS:
                value = request[field].strip().lower()

                if value not in ("true", "false"):
                    raise ValueError(
                        f"Invalid Boolean value: {field}"
                    )

                request[field] = value == "true"

            request_start = time.perf_counter()

            decision = evaluate_request(request)

            audit_blob = write_audit_log(
                request, decision
            )

            processed = {
                **request,
                **decision,
                "AuditLog": audit_blob
            }

            entity = {
                "PartitionKey": request["RiskLevel"],
                "RowKey": request["RequestID"],
                **processed
            }

            table.upsert_entity(entity=entity)

            processed["ProcessingTimeMs"] = round(
                (time.perf_counter() - request_start)
                * 1000,
                2
            )

            results.append(processed)

            print(
                f"{request['RequestID']} | "
                f"{request['RiskLevel']} | "
                f"{decision['Status']} | "
                f"{decision['DecisionReason']}"
            )

    df = pd.DataFrame(results)
    df.to_csv(OUTPUT_FILE, index=False)

    elapsed = time.perf_counter() - start_time

    print("\nAUTOMATION RESULTS")
    print("------------------")
    print(f"Total processed: {len(df)}")

    print("\nDecision breakdown:")
    print(df["Status"].value_counts().to_string())

    print("\nWorkflow breakdown:")
    print(df["Workflow"].value_counts().to_string())

    print("\nAverage processing time:")
    print(f"{df['ProcessingTimeMs'].mean():.2f} ms")

    print(f"\nTotal execution time: {elapsed:.2f} seconds")
    print(f"[SUCCESS] Results saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    process_requests()
