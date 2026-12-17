# Azure Access Automation & Governance Analytics

## Project Overview

An automated application access request and governance analytics solution built using Python, Azure Storage SDK, Azurite, and Microsoft Excel.

This project simulates an enterprise identity and access management environment by evaluating employee access requests, enforcing security policies, routing approval decisions, maintaining audit records, and reporting operational performance.

## Key Results

| Metric | Result |
|---|---:|
| Access requests processed | 100 |
| Conditional approval workflows | 3 |
| Applications supported | 9 |
| Departments supported | 6 |
| Approved requests | 58 |
| Pending requests | 20 |
| Denied requests | 22 |
| Average machine processing time | 20.78 ms |
| Total execution time | 2.13 seconds |
| Estimated administrative effort reduction | 73.32% |
| Estimated hours saved per 100 requests | 3.05 |
| Automated tests passed | 10/10 |
| Verified audit records | 100/100 |

## Technologies

- Python
- Azure Storage SDK
- Azure Table Storage
- Azure Blob Storage
- Azurite
- Pandas
- OpenPyXL
- Microsoft Excel
- Python unittest
- Git and GitHub

## System Architecture

```mermaid
flowchart TD
    A[Simulated Access Requests] --> B[Python Approval Engine]
    B --> C{Security Validation}
    C -->|Failed| D[Denied]
    C -->|Passed| E{Application Risk}
    E -->|Low| F[Automatic Approval]
    E -->|Medium| G[Manager Approval]
    E -->|High| H[Manager and Security Approval]
    D --> I[Decision Processing]
    F --> I
    G --> I
    H --> I
    I --> J[Azure Table Storage]
    I --> K[Azure Blob Audit Logs]
    I --> L[Processed CSV Dataset]
    L --> M[Performance Evaluation]
    L --> N[Excel Governance Dashboard]
    M --> N
```

## Conditional Approval Workflows

| Risk Level | Approval Requirements |
|---|---|
| Low | MFA and completed security training |
| Medium | Security requirements and manager approval |
| High | Security requirements, manager approval, and security approval |

Requests missing required approvals are marked as pending and assigned to the appropriate review team.

Requests failing mandatory security checks are denied.

## Security and Governance Controls

- Multi-factor authentication validation
- Mandatory security training validation
- Application risk classification verification
- Risk classification manipulation prevention
- Manager and security approval enforcement
- Human escalation for incomplete approvals
- Policy version tracking
- Timestamped audit records
- Unique request and audit event identifiers

## Azure Storage Integration

Azurite provides a local Azure Storage emulation environment.

### Azure Table Storage

The AccessRequests table stores evaluated requests, approval decisions, assigned review teams, policy versions, and audit record references.

### Azure Blob Storage

The audit-logs container stores individual JSON audit events documenting security checks, approval decisions, timestamps, and decision reasons.

All 100 stored requests and their linked audit records were successfully verified.

## Governance Analytics Dashboard

The Excel workbook includes four worksheets:

- Dashboard
- Access Requests
- Performance
- Governance Policies

The dashboard includes five KPIs:

- Total access requests
- Approval rate
- Average machine processing time
- Pending requests
- High-risk requests

Additional features include a department selection dropdown, formula-driven charts, sortable request records, conditional formatting, and performance analytics.

[Download the Excel Governance Dashboard](reports/governance_dashboard.xlsx)

The workbook has been generated successfully. Interactive functionality is pending verification in Excel.

## Performance Evaluation

The automation processed 100 requests in 2.13 seconds, with an average machine processing time of 20.78 milliseconds.

A scenario-based administrative effort model estimates:

| Processing Method | Estimated Time per Request |
|---|---:|
| Manual processing | 150 seconds |
| Automated processing with human review | 40.02 seconds |

Estimated administrative effort reduction: 73.32%.

Estimated administrative time saved per 100 requests: 3.05 hours.

Manual and remaining human review durations are documented simulation assumptions rather than observed employee timings. Machine execution time was measured during processing. Human approval waiting time is excluded.

## Automated Testing

Ten automated unit tests validate:

- Low-risk automatic approval
- Medium-risk manager approval
- High-risk dual approval
- Manager approval escalation
- Security approval escalation
- Missing MFA rejection
- Incomplete security training rejection
- Unknown application rejection
- Risk classification manipulation prevention

All ten tests passed successfully.

## Repository Structure

```text
azure-access-governance/
├── src/
│   ├── storage.py
│   ├── verify_storage.py
│   ├── generate_requests.py
│   ├── approval_engine.py
│   ├── audit_logger.py
│   ├── process_requests.py
│   ├── verify_results.py
│   ├── performance_evaluation.py
│   └── analytics.py
├── tests/
│   └── test_workflows.py
├── data/
│   ├── access_requests.csv
│   └── processed_requests.csv
├── reports/
│   ├── performance_metrics.json
│   └── governance_dashboard.xlsx
├── .env.example
├── .gitignore
├── package.json
├── package-lock.json
├── requirements.txt
└── README.md
```

## Installation and Execution

Create and activate a Python virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
npm ci
```

Configure the local storage connection:

```bash
cp .env.example .env
```

Start Azurite in a separate terminal:

```bash
mkdir -p .azurite
npx azurite --location .azurite --debug azurite-debug.log
```

Run the automation pipeline:

```bash
python src/storage.py
python src/verify_storage.py
python src/generate_requests.py
python src/process_requests.py
python src/verify_results.py
python -m unittest discover -s tests -v
python src/performance_evaluation.py
python src/analytics.py
```

## Project Scope and Limitations

This project uses fictional employee data and Azure Storage emulation through Azurite.

It does not provision real application access, connect to production identity systems, or deploy resources to a live Azure subscription.

Approval and escalation decisions are simulated. Audit records demonstrate traceability but are not production-grade immutable security logs.

Performance improvement estimates are scenario-based and should not be interpreted as measured enterprise productivity improvements.

## Author

Sadia Rahim

Rutgers University - New Brunswick

Information Technology & Informatics and Data Science

[LinkedIn](https://www.linkedin.com/in/sadia-rahim-323264250/)
