
import json
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

REPORTS_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_DIR / "processed_requests.csv")

# Assumed manual administrative effort in seconds.
# These are simulation assumptions, not observed timings.
MANUAL_TASKS = {
    "Review request details": 30,
    "Validate application risk": 20,
    "Check MFA and security training": 30,
    "Verify required approvals": 30,
    "Record decision": 20,
    "Create audit record": 20
}

# Assumed remaining human administrative effort.
# Human approval waiting time is excluded.
AUTOMATED_HUMAN_TASKS = {
    "Review automated outcome": 20,
    "Confirm decision or escalation": 20
}

manual_seconds = sum(MANUAL_TASKS.values())

machine_seconds = (
    df["ProcessingTimeMs"].mean() / 1000
)

automated_seconds = (
    sum(AUTOMATED_HUMAN_TASKS.values())
    + machine_seconds
)

reduction = (
    (manual_seconds - automated_seconds)
    / manual_seconds
) * 100

request_count = len(df)

manual_total = manual_seconds * request_count
automated_total = automated_seconds * request_count

hours_saved = (
    manual_total - automated_total
) / 3600

results = {
    "TotalRequests": request_count,
    "ManualTasksSeconds": MANUAL_TASKS,
    "AutomatedHumanTasksSeconds": AUTOMATED_HUMAN_TASKS,
    "ManualSecondsPerRequest": round(manual_seconds, 2),
    "AutomatedSecondsPerRequest": round(
        automated_seconds, 4
    ),
    "AverageMachineProcessingMs": round(
        df["ProcessingTimeMs"].mean(), 2
    ),
    "EstimatedReductionPercent": round(reduction, 2),
    "EstimatedManualTotalMinutes": round(
        manual_total / 60, 2
    ),
    "EstimatedAutomatedTotalMinutes": round(
        automated_total / 60, 2
    ),
    "EstimatedHoursSaved": round(hours_saved, 2),
    "Methodology": (
        "Scenario-based administrative effort estimate "
        "using assumed manual and human review durations "
        "and measured machine execution time. "
        "Human approval waiting time is excluded."
    )
}

output = REPORTS_DIR / "performance_metrics.json"

with open(output, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=2)

print("\nPERFORMANCE EVALUATION")
print("----------------------")

print(f"Requests evaluated: {request_count}")
print(f"Manual effort per request: {manual_seconds:.2f} sec")
print(f"Automated effort per request: {automated_seconds:.4f} sec")
print(f"Machine processing: {machine_seconds * 1000:.2f} ms")
print(f"Estimated effort reduction: {reduction:.2f}%")
print(f"Estimated manual total: {manual_total / 60:.2f} min")
print(f"Estimated automated total: {automated_total / 60:.2f} min")
print(f"Estimated hours saved: {hours_saved:.2f}")

print("\nNOTE: Manual and human review durations are assumptions.")
print("Machine execution time is measured.")
print(f"\n[SUCCESS] Metrics saved to {output}")
