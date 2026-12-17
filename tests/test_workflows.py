
import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "src")
)

from approval_engine import evaluate_request


class TestApprovalWorkflows(unittest.TestCase):

    def setUp(self):
        self.request = {
            "Application": "Microsoft Teams",
            "RiskLevel": "Low",
            "MFAEnabled": True,
            "TrainingCompleted": True,
            "ManagerApproved": True,
            "SecurityApproved": True
        }

    def test_low_risk_auto_approval(self):
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Approved")

    def test_missing_mfa_denied(self):
        self.request["MFAEnabled"] = False
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Denied")

    def test_incomplete_training_denied(self):
        self.request["TrainingCompleted"] = False
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Denied")

    def test_medium_risk_manager_approved(self):
        self.request["Application"] = "Power BI"
        self.request["RiskLevel"] = "Medium"
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Approved")

    def test_medium_risk_manager_pending(self):
        self.request["Application"] = "Power BI"
        self.request["RiskLevel"] = "Medium"
        self.request["ManagerApproved"] = False
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Pending")
        self.assertEqual(
            result["AssignedTo"],
            "Department Manager"
        )

    def test_high_risk_all_approvals(self):
        self.request["Application"] = "Azure Admin Portal"
        self.request["RiskLevel"] = "High"
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Approved")

    def test_high_risk_security_pending(self):
        self.request["Application"] = "Azure Admin Portal"
        self.request["RiskLevel"] = "High"
        self.request["SecurityApproved"] = False
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Pending")
        self.assertEqual(result["AssignedTo"], "IT Security")

    def test_high_risk_manager_pending(self):
        self.request["Application"] = "Finance Database"
        self.request["RiskLevel"] = "High"
        self.request["ManagerApproved"] = False
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Pending")

    def test_unknown_application_denied(self):
        self.request["Application"] = "Unknown Application"
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Denied")

    def test_risk_manipulation_denied(self):
        self.request["Application"] = "Azure Admin Portal"
        self.request["RiskLevel"] = "Low"
        result = evaluate_request(self.request)
        self.assertEqual(result["Status"], "Denied")


if __name__ == "__main__":
    unittest.main(verbosity=2)
