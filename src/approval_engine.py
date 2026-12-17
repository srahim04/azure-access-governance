
from datetime import datetime, timezone


POLICY_VERSION = "1.0"

APPLICATION_RISKS = {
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


def evaluate_request(request):
    risk = APPLICATION_RISKS.get(request["Application"])

    workflow = {
        "Low": "Automatic Approval",
        "Medium": "Manager Approval",
        "High": "Manager and Security Approval"
    }.get(risk, "Manual Security Review")

    status = "Pending"
    reason = ""
    assigned_to = "IT Security"

    # Validate application and risk classification
    if risk is None or risk != request["RiskLevel"]:
        status = "Denied"
        reason = "Invalid application or risk classification"

    # Enforce mandatory security requirements
    elif not request["MFAEnabled"]:
        status = "Denied"
        reason = "Multi-factor authentication is required"

    elif not request["TrainingCompleted"]:
        status = "Denied"
        reason = "Mandatory security training incomplete"

    # Workflow 1: Low-risk applications
    elif risk == "Low":
        status = "Approved"
        reason = "All mandatory security checks passed"
        assigned_to = "Automation Engine"

    # Workflow 2: Medium-risk applications
    elif risk == "Medium":
        if request["ManagerApproved"]:
            status = "Approved"
            reason = "Manager approval verified"
            assigned_to = "Automation Engine"
        else:
            reason = "Awaiting manager approval"
            assigned_to = "Department Manager"

    # Workflow 3: High-risk applications
    elif risk == "High":
        if not request["ManagerApproved"]:
            reason = "Awaiting manager approval"
            assigned_to = "Department Manager"

        elif not request["SecurityApproved"]:
            reason = "Awaiting security approval"
            assigned_to = "IT Security"

        else:
            status = "Approved"
            reason = "Manager and security approvals verified"
            assigned_to = "Automation Engine"

    return {
        "Status": status,
        "Workflow": workflow,
        "DecisionReason": reason,
        "AssignedTo": assigned_to,
        "PolicyVersion": POLICY_VERSION,
        "ProcessedAt": datetime.now(
            timezone.utc
        ).isoformat()
    }
