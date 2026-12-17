
import json
from datetime import datetime, timezone
from uuid import uuid4

from storage import get_audit_container


def write_audit_log(request, decision):
    event_id = str(uuid4())

    audit_event = {
        "EventID": event_id,
        "EventType": "AccessRequestEvaluated",
        "RequestID": request["RequestID"],
        "EmployeeID": request["EmployeeID"],
        "Application": request["Application"],
        "RiskLevel": request["RiskLevel"],
        "PreviousStatus": request["Status"],
        "NewStatus": decision["Status"],
        "Workflow": decision["Workflow"],
        "DecisionReason": decision["DecisionReason"],
        "AssignedTo": decision["AssignedTo"],
        "MFAEnabled": request["MFAEnabled"],
        "TrainingCompleted": request["TrainingCompleted"],
        "ManagerApproved": request["ManagerApproved"],
        "SecurityApproved": request["SecurityApproved"],
        "PolicyVersion": decision["PolicyVersion"],
        "Timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }

    container = get_audit_container()

    blob_name = (
        f"{request['RequestID']}/{event_id}.json"
    )

    container.upload_blob(
        name=blob_name,
        data=json.dumps(audit_event, indent=2),
        overwrite=False
    )

    return blob_name
