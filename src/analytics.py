
import json
from pathlib import Path

import pandas as pd

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment
)
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter
from openpyxl.workbook.properties import CalcProperties


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"

df = pd.read_csv(DATA_DIR / "processed_requests.csv")

with open(
    REPORTS_DIR / "performance_metrics.json",
    encoding="utf-8"
) as file:
    metrics = json.load(file)

wb = Workbook()
wb.calculation = CalcProperties(
    calcMode="auto",
    fullCalcOnLoad=True
)

dashboard = wb.active
dashboard.title = "Dashboard"

requests = wb.create_sheet("Access Requests")
performance = wb.create_sheet("Performance")
policies = wb.create_sheet("Governance Policies")

NAVY = "142D4E"
BLUE = "2563EB"
GREEN = "15803D"
RED = "DC2626"
AMBER = "B45309"
WHITE = "FFFFFF"
LIGHT = "F1F5F9"
GRAY = "64748B"


def fill(color):
    return PatternFill("solid", fgColor=color)


def banner(ws, title, subtitle, end_col):
    ws.merge_cells(
        start_row=1, start_column=1,
        end_row=2, end_column=end_col
    )

    ws["A1"] = title
    ws["A1"].font = Font(
        size=22, bold=True, color=WHITE
    )
    ws["A1"].alignment = Alignment(
        vertical="center"
    )

    for row in ws.iter_rows(
        min_row=1, max_row=2,
        max_col=end_col
    ):
        for cell in row:
            cell.fill = fill(NAVY)

    ws.merge_cells(
        start_row=3, start_column=1,
        end_row=3, end_column=end_col
    )

    ws["A3"] = subtitle
    ws["A3"].font = Font(
        size=11, color=GRAY, italic=True
    )

    ws.sheet_view.showGridLines = False


def style_header(ws, row):
    for cell in ws[row]:
        if cell.value is not None:
            cell.fill = fill(NAVY)
            cell.font = Font(
                bold=True, color=WHITE
            )
            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True
            )


# -----------------------------------
# ACCESS REQUESTS WORKSHEET
# -----------------------------------

requests.append(df.columns.tolist())

for record in df.itertuples(
    index=False, name=None
):
    requests.append(list(record))

style_header(requests, 1)

last_row = requests.max_row
last_col = requests.max_column

table = Table(
    displayName="AccessRequestTable",
    ref=(
        f"A1:"
        f"{get_column_letter(last_col)}{last_row}"
    )
)

table.tableStyleInfo = TableStyleInfo(
    name="TableStyleMedium2",
    showFirstColumn=False,
    showLastColumn=False,
    showRowStripes=True,
    showColumnStripes=False
)

requests.add_table(table)
requests.freeze_panes = "D2"
requests.sheet_view.showGridLines = False

for index, column in enumerate(
    df.columns, start=1
):
    width = min(
        max(
            len(column) + 3,
            df[column].astype(str).str.len().max() + 2
        ),
        45
    )

    requests.column_dimensions[
        get_column_letter(index)
    ].width = width

columns = {
    name: get_column_letter(index)
    for index, name in enumerate(
        df.columns, start=1
    )
}

status_col = columns["Status"]
risk_col = columns["RiskLevel"]

for status, color in [
    ("Approved", "DCFCE7"),
    ("Pending", "FEF3C7"),
    ("Denied", "FEE2E2")
]:
    requests.conditional_formatting.add(
        f"{status_col}2:{status_col}{last_row}",
        FormulaRule(
            formula=[
                f'${status_col}2="{status}"'
            ],
            fill=fill(color)
        )
    )

requests.conditional_formatting.add(
    f"{risk_col}2:{risk_col}{last_row}",
    FormulaRule(
        formula=[f'${risk_col}2="High"'],
        fill=fill("FEE2E2")
    )
)


# -----------------------------------
# INTERACTIVE DASHBOARD
# -----------------------------------

banner(
    dashboard,
    "Azure Access Governance",
    "Access management, security and automation analytics",
    15
)

for col in range(1, 16):
    dashboard.column_dimensions[
        get_column_letter(col)
    ].width = 13

dashboard["A5"] = "Department:"
dashboard["A5"].font = Font(bold=True)

dashboard.merge_cells("B5:E5")
dashboard["B5"] = "All Departments"
dashboard["B5"].fill = fill("DBEAFE")
dashboard["B5"].font = Font(
    bold=True, color=BLUE
)

departments = [
    "All Departments"
] + sorted(df["Department"].unique())

validation = DataValidation(
    type="list",
    formula1='"' + ",".join(departments) + '"'
)

validation.errorTitle = "Invalid department"
validation.error = "Select a department from the list."
validation.showErrorMessage = True
validation.errorStyle = "stop"
validation.allow_blank = False

dashboard.add_data_validation(validation)
validation.add(dashboard["B5"])

dashboard.merge_cells("G5:O5")
dashboard["G5"] = (
    "Select a department to update the KPIs and charts."
)
dashboard["G5"].font = Font(
    italic=True, color=GRAY
)

department_range = (
    f"'Access Requests'!"
    f"${columns['Department']}$2:"
    f"${columns['Department']}${last_row}"
)

status_range = (
    f"'Access Requests'!"
    f"${status_col}$2:"
    f"${status_col}${last_row}"
)

risk_range = (
    f"'Access Requests'!"
    f"${risk_col}$2:"
    f"${risk_col}${last_row}"
)

time_range = (
    f"'Access Requests'!"
    f"${columns['ProcessingTimeMs']}$2:"
    f"${columns['ProcessingTimeMs']}${last_row}"
)

total_formula = (
    f'=IF($B$5="All Departments",'
    f'COUNTA({department_range}),'
    f'COUNTIF({department_range},$B$5))'
)


def filtered_count(data_range, value):
    return (
        f'=IF($B$5="All Departments",'
        f'COUNTIF({data_range},"{value}"),'
        f'COUNTIFS({department_range},$B$5,'
        f'{data_range},"{value}"))'
    )


approval_formula = (
    f'=IFERROR(IF($B$5="All Departments",'
    f'COUNTIF({status_range},"Approved"),'
    f'COUNTIFS({department_range},$B$5,'
    f'{status_range},"Approved"))/A8,0)'
)

average_formula = (
    f'=IFERROR(IF($B$5="All Departments",'
    f'AVERAGE({time_range}),'
    f'AVERAGEIF({department_range},'
    f'$B$5,{time_range})),0)'
)

kpis = [
    (
        "Total Requests",
        total_formula,
        BLUE,
        "0"
    ),
    (
        "Approval Rate",
        approval_formula,
        GREEN,
        "0.0%"
    ),
    (
        "Avg. Processing (ms)",
        average_formula,
        BLUE,
        "0.00"
    ),
    (
        "Pending Requests",
        filtered_count(status_range, "Pending"),
        AMBER,
        "0"
    ),
    (
        "High-Risk Requests",
        filtered_count(risk_range, "High"),
        RED,
        "0"
    )
]

for index, (label, formula, color, fmt) in enumerate(kpis):

    start_col = index * 3 + 1
    end_col = start_col + 2

    dashboard.merge_cells(
        start_row=7,
        start_column=start_col,
        end_row=7,
        end_column=end_col
    )

    dashboard.merge_cells(
        start_row=8,
        start_column=start_col,
        end_row=10,
        end_column=end_col
    )

    label_cell = dashboard.cell(7, start_col)
    label_cell.value = label
    label_cell.font = Font(
        bold=True, color=WHITE, size=11
    )
    label_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    value_cell = dashboard.cell(8, start_col)
    value_cell.value = formula
    value_cell.font = Font(
        size=25, bold=True, color=color
    )
    value_cell.number_format = fmt
    value_cell.alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    for col in range(start_col, end_col + 1):
        dashboard.cell(7, col).fill = fill(NAVY)

        for row in range(8, 11):
            dashboard.cell(row, col).fill = fill(LIGHT)

dashboard.row_dimensions[7].height = 25

# Chart source tables

dashboard["A29"] = "Decision"
dashboard["B29"] = "Requests"

for row, status in enumerate(
    ["Approved", "Pending", "Denied"],
    start=30
):
    dashboard.cell(row, 1, status)
    dashboard.cell(
        row, 2,
        filtered_count(status_range, status)
    )

dashboard["I29"] = "Risk Level"
dashboard["J29"] = "Requests"

for row, risk in enumerate(
    ["Low", "Medium", "High"],
    start=30
):
    dashboard.cell(row, 9, risk)
    dashboard.cell(
        row, 10,
        filtered_count(risk_range, risk)
    )

style_header(dashboard, 29)

# Decision chart

decision_chart = BarChart()
decision_chart.title = "Access Request Decisions"
decision_chart.y_axis.title = "Requests"
decision_chart.style = 10
decision_chart.legend = None

decision_chart.add_data(
    Reference(
        dashboard,
        min_col=2,
        min_row=29,
        max_row=32
    ),
    titles_from_data=True
)

decision_chart.set_categories(
    Reference(
        dashboard,
        min_col=1,
        min_row=30,
        max_row=32
    )
)

decision_chart.series[0].graphicalProperties.solidFill = BLUE

decision_chart.width = 17
decision_chart.height = 9

dashboard.add_chart(decision_chart, "A12")

# Risk distribution chart

risk_chart = DoughnutChart()
risk_chart.title = "Risk Classification"
risk_chart.style = 10
risk_chart.holeSize = 55

risk_chart.add_data(
    Reference(
        dashboard,
        min_col=10,
        min_row=29,
        max_row=32
    ),
    titles_from_data=True
)

risk_chart.set_categories(
    Reference(
        dashboard,
        min_col=9,
        min_row=30,
        max_row=32
    )
)

risk_chart.width = 15
risk_chart.height = 9

dashboard.add_chart(risk_chart, "I12")

dashboard.merge_cells("A35:O35")
dashboard["A35"] = (
    "Demonstration environment: fictional employee data "
    "processed using Python and Azure Storage emulation."
)
dashboard["A35"].font = Font(
    italic=True, color=GRAY
)

dashboard.freeze_panes = "A7"


# -----------------------------------
# PERFORMANCE WORKSHEET
# -----------------------------------

banner(
    performance,
    "Automation Performance",
    "Measured execution and estimated administrative effort",
    8
)

performance.column_dimensions["A"].width = 43
performance.column_dimensions["B"].width = 24

performance["A5"] = "Performance Metric"
performance["B5"] = "Result"

performance_rows = [
    ("Requests evaluated", metrics["TotalRequests"]),
    (
        "Manual effort per request (sec)",
        metrics["ManualSecondsPerRequest"]
    ),
    (
        "Automated effort per request (sec)",
        metrics["AutomatedSecondsPerRequest"]
    ),
    (
        "Measured machine processing (ms)",
        metrics["AverageMachineProcessingMs"]
    ),
    (
        "Estimated effort reduction",
        metrics["EstimatedReductionPercent"] / 100
    ),
    (
        "Estimated manual total (min)",
        metrics["EstimatedManualTotalMinutes"]
    ),
    (
        "Estimated automated total (min)",
        metrics["EstimatedAutomatedTotalMinutes"]
    ),
    (
        "Estimated hours saved",
        metrics["EstimatedHoursSaved"]
    )
]

for row, (label, value) in enumerate(
    performance_rows, start=6
):
    performance.cell(row, 1, label)
    performance.cell(row, 2, value)

    for col in [1, 2]:
        performance.cell(row, col).fill = fill(LIGHT)

performance["B10"].number_format = "0.00%"
performance["B10"].font = Font(
    bold=True, color=GREEN
)

style_header(performance, 5)

performance["A16"] = "Manual Task"
performance["B16"] = "Assumed Seconds"

for row, (task, seconds) in enumerate(
    metrics["ManualTasksSeconds"].items(),
    start=17
):
    performance.cell(row, 1, task)
    performance.cell(row, 2, seconds)

style_header(performance, 16)

performance["A25"] = "Remaining Human Task"
performance["B25"] = "Assumed Seconds"

for row, (task, seconds) in enumerate(
    metrics["AutomatedHumanTasksSeconds"].items(),
    start=26
):
    performance.cell(row, 1, task)
    performance.cell(row, 2, seconds)

style_header(performance, 25)

performance["A30"] = "Methodology"
performance["A30"].font = Font(
    bold=True, color=NAVY
)

performance.merge_cells("A31:H33")
performance["A31"] = metrics["Methodology"]
performance["A31"].alignment = Alignment(
    wrap_text=True,
    vertical="center"
)

performance["A36"] = "Processing Method"
performance["B36"] = "Estimated Minutes"

performance["A37"] = "Manual"
performance["B37"] = metrics[
    "EstimatedManualTotalMinutes"
]

performance["A38"] = "Automated"
performance["B38"] = metrics[
    "EstimatedAutomatedTotalMinutes"
]

style_header(performance, 36)

performance_chart = BarChart()
performance_chart.type = "bar"
performance_chart.title = "Estimated Administrative Effort"
performance_chart.x_axis.title = "Minutes"
performance_chart.legend = None
performance_chart.style = 10

performance_chart.add_data(
    Reference(
        performance,
        min_col=2,
        min_row=36,
        max_row=38
    ),
    titles_from_data=True
)

performance_chart.set_categories(
    Reference(
        performance,
        min_col=1,
        min_row=37,
        max_row=38
    )
)

performance_chart.width = 16
performance_chart.height = 10

performance.add_chart(
    performance_chart, "D5"
)


# -----------------------------------
# GOVERNANCE POLICIES WORKSHEET
# -----------------------------------

banner(
    policies,
    "Governance Policies",
    "Simulated enterprise access control requirements",
    4
)

policy_rows = [
    [
        "POL-001",
        "All requests",
        "MFA must be enabled",
        "Deny if MFA is missing"
    ],
    [
        "POL-002",
        "All requests",
        "Security training must be completed",
        "Deny if training is incomplete"
    ],
    [
        "POL-003",
        "Low risk",
        "Mandatory security checks must pass",
        "Automatic approval"
    ],
    [
        "POL-004",
        "Medium risk",
        "Manager approval is required",
        "Escalate if approval is missing"
    ],
    [
        "POL-005",
        "High risk",
        "Manager and security approvals required",
        "Escalate missing approvals"
    ],
    [
        "POL-006",
        "All requests",
        "Application risk must match policy",
        "Deny invalid risk classification"
    ],
    [
        "POL-007",
        "All requests",
        "Record each evaluated decision",
        "Store audit event in Blob Storage"
    ]
]

for col, heading in enumerate(
    ["Policy ID", "Scope", "Requirement", "Action"],
    start=1
):
    policies.cell(5, col, heading)

for row, record in enumerate(
    policy_rows, start=6
):
    for col, value in enumerate(
        record, start=1
    ):
        cell = policies.cell(row, col, value)
        cell.alignment = Alignment(
            wrap_text=True,
            vertical="center"
        )
        cell.fill = fill(LIGHT)

    policies.row_dimensions[row].height = 36

style_header(policies, 5)

for col, width in [
    ("A", 15),
    ("B", 20),
    ("C", 48),
    ("D", 45)
]:
    policies.column_dimensions[col].width = width

policies.freeze_panes = "A6"

policies.merge_cells("A15:D16")
policies["A15"] = (
    "Policy version 1.0. These rules are fictional "
    "and do not represent Microsoft's official "
    "security policies."
)
policies["A15"].alignment = Alignment(
    wrap_text=True,
    vertical="center"
)
policies["A15"].font = Font(
    italic=True, color=GRAY
)


# -----------------------------------
# SAVE WORKBOOK
# -----------------------------------

output = REPORTS_DIR / "governance_dashboard.xlsx"

wb.save(output)

print("\nGOVERNANCE DASHBOARD")
print("--------------------")
print(f"Requests included: {len(df)}")
print(f"Worksheets created: {len(wb.sheetnames)}")
print("Interactive department filter: Enabled")
print("KPI formulas: 5")
print("Charts created: 3")
print("Conditional formatting: Enabled")
print(f"\n[SUCCESS] Dashboard saved to {output}")
