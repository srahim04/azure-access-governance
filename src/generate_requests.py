
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

APPLICATIONS = {
    "Microsoft Teams": "Low",
    "SharePoint": "Low",
    "Microsoft Outlook": "Low",
    "Power BI": "Medium",
    "Salesforce": "Medium",
    "ServiceNow": "Medium",
    "Azure Admin Portal": "High",
    "Finance Database": "High",
    "HR Management System": "High"
}

DEPARTMENTS = [
    "Information Technology",
    "Finance",
    "Human Resources",
    "Operations",
    "Marketing",
    "Customer Support"
]

EMPLOYMENT_TYPES = [
    "Full-Time",
    "Part-Time",
    "Contractor"
]

JUSTIFICATIONS = [
    "New employee onboarding",
    "Project assignment",
    "Department transfer",
    "Business reporting",
    "Daily operational responsibilities"
]


def generate_requests(count=100):
    requests = []

    for i in range(1, count + 1):
        application = random.choice(
            list(APPLICATIONS.keys())
        )

        request = {
            "RequestID": f"REQ-{i:04d}",
            "EmployeeID": f"EMP-{1000 + i}",
            "Department": random.choice(DEPARTMENTS),
            "EmploymentType": random.choice(
                EMPLOYMENT_TYPES
            ),
            "Application": application,
            "RiskLevel": APPLICATIONS[application],
            "Justification": random.choice(
                JUSTIFICATIONS
            ),
            "ManagerApproved": random.random() < 0.75,
            "SecurityApproved": random.random() < 0.60,
            "MFAEnabled": random.random() < 0.85,
            "TrainingCompleted": random.random() < 0.90,
            "RequestedAt": (
                datetime.now(timezone.utc)
                - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23)
                )
            ).isoformat(),
            "Status": "Submitted"
        }

        requests.append(request)

    return pd.DataFrame(requests)


if __name__ == "__main__":
    df = generate_requests(100)

    output_path = DATA_DIR / "access_requests.csv"

    df.to_csv(output_path, index=False)

    print("\nACCESS REQUEST GENERATION")
    print("-------------------------")
    print(f"Total requests generated: {len(df)}")
    print(f"Unique request IDs: {df['RequestID'].nunique()}")
    print(f"Applications: {df['Application'].nunique()}")
    print(f"Departments: {df['Department'].nunique()}")

    print("\nRisk Level Distribution:")
    print(df["RiskLevel"].value_counts().to_string())

    print("\nEmployment Type Distribution:")
    print(df["EmploymentType"].value_counts().to_string())

    print(f"\n[SUCCESS] Dataset saved to {output_path}")
