# 🚀 DataOps AI – Intelligent Data Pipeline Incident Investigation & Remediation

**An AI-assisted Data Engineering solution that investigates pipeline failures, retrieves historical engineering knowledge, and executes human-approved remediation actions.**

## 🎯 Problem Statement

Data Engineering teams frequently encounter recurring failures in Azure Data Factory and Azure Databricks pipelines.

Engineers often spend considerable time:
- Investigating pipeline failures.
- Analysing error messages and execution logs.
- Searching for previously resolved incidents.
- Repeating the same troubleshooting process.
- Applying and validating corrective actions.

DataOps AI aims to reduce repetitive troubleshooting by combining AI-assisted investigation, persistent engineering knowledge, and controlled remediation.

## 💡 Solution

DataOps AI is a Python-based application that integrates Streamlit and Meko MCP to investigate data pipeline incidents and retrieve previously engineer-verified solutions.

It also includes a simulated Databricks environment to demonstrate duplicate-record detection, Delta MERGE error recovery, and post-execution validation.

## ✨ Key Features

- **Incident Investigation:** Classifies common data pipeline failures.
- **Persistent Engineering Memory:** Retrieves previously verified solutions using Meko.
- **Knowledge Retrieval:** Searches troubleshooting documentation and historical incident knowledge.
- **Human-in-the-Loop Verification:** Allows engineers to review and approve technical resolutions.
- **AI-Assisted Remediation:** Retrieves relevant fixes and presents proposed corrective actions.
- **Simulated Pipeline Recovery:** Demonstrates deterministic source deduplication and corrected MERGE execution.
- **Post-Execution Validation:** Checks duplicate business keys and expected output values.
- **Execution History:** Tracks successful remediation attempts and validation results.

## 🏗️ Architecture

```text
Engineer / User
       |
       v
Streamlit Application
       |
       v
Incident Investigation
       |
       v
Meko MCP
  |             |
Memory      Knowledge Base
  |             |
  +------+------+
         |
         v
Engineer Verification
         |
         v
Remediation Approval
         |
         v
Python Remediation Engine
         |
         v
Dummy Databricks Environment
         |
         v
Post-Execution Validation
         |
         v
Execution History
```

## 🧪 Example Use Case

**Scenario:** Delta MERGE failure.

Error:
`DELTA_MULTIPLE_SOURCE_ROW_MATCHING_TARGET_ROW_IN_MERGE`

Root cause:
Multiple source records match the same target business key.

Proposed resolution:
- Identify duplicate source business keys.
- Retain the latest valid record using `update_timestamp`.
- Execute the corrected MERGE operation.
- Validate uniqueness and expected output values.

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| User Interface | Streamlit |
| AI Context and Memory | Meko MCP |
| Data Processing | Pandas |
| Integration | Model Context Protocol |
| Data Engineering Concepts | Azure Data Factory, Databricks, Delta Lake, MERGE |

## ⚙️ Current Implementation Status

- Incident investigation and classification: Implemented.
- Meko memory and knowledge retrieval: Implemented.
- Engineer verification: Implemented.
- Simulated Databricks remediation: Implemented.
- Human-approved execution: Implemented.
- Post-execution validation: Implemented.
- Session-based execution history: Implemented.

## 🚧 Future Roadmap

- Integrate Azure OpenAI for advanced root-cause analysis.
- Replace Meko with an Azure AI Search-based knowledge retrieval option.
- Implement multi-agent investigation and remediation workflows.
- Integrate real Azure Data Factory and Databricks APIs.
- Add automated monitoring and failure detection.
- Introduce secure execution policies, audit logging and recovery mechanisms.

## ⚠️ Implementation Note

The current version is a working prototype. Databricks remediation is demonstrated using a local Python/Pandas simulation, not a live Azure Databricks workspace. Real Azure integration is planned.

## 👩‍💻 Author

Developed as an AI + Data Engineering project exploring intelligent pipeline troubleshooting, persistent engineering memory, and human-approved remediation.
