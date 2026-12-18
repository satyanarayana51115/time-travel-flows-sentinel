# Time Travel Flows Sentinel

A **Zero-LLM Deterministic Workflow Replay & State-Snapshot Auditor** built with **Python, Freezegun, FastAPI, Pydantic, Pytest, and Streamlit**.

It executes multi-step business workflows at frozen UTC timestamps, captures immutable state snapshots at every step, and supports deterministic **time-travel (rewind & alternate branch replay)** to catch edge-case billing, expiry, and state-transition bugs without relying on flaky real-time delays or paid LLM APIs.

---

## Live Portfolio & Author

* **Author:** Manepalli Satyanarayana (Satya)

* **GitHub:** [satyanarayana51115](https://github.com/satyanarayana51115)

* **Portfolio:** [satya-automation-portfolio](https://satyanarayana51115.github.io/satya-automation-portfolio/)

---

## Visual Showcase

### 1. Unpaid Cutoff Scenario (`Day 18 -> SUSPENDED`)
![Dashboard Suspended](assets/dashboard_suspended.png)

### 2. Time-Travel Alternate Branch (`Day 16 Payment -> ACTIVE_PAID`)
![Dashboard Active Paid](assets/dashboard_active_paid.png)

### 3. Automated Pytest Execution Proof (`4 passed, 0 warnings`)
![Terminal Pytest Proof](assets/terminal_pytest_proof.png)

### 4. Self-Contained HTML Audit Report
![HTML Audit Report](assets/html_audit_report.png)

---

## Project Structure

```text
time-travel-flows-sentinel/
├── assets/                          # Dashboard, terminal, and HTML report screenshots
├── reports/                         # Automated pytest HTML report output
│   └── time_travel_audit_report.html
├── src/
│   ├── __init__.py
│   ├── flow_engine.py               # TimeTravelFlowEngine & FlowSnapshot (Freezegun + Pydantic)
│   ├── workflows.py                 # Subscription trial, expiry, grace period & payment flows
│   └── api.py                       # FastAPI simulation & health endpoints
├── tests/
│   ├── __init__.py
│   └── test_time_travel_flows.py    # 4 automated tests covering API, suspension, payment & rewind
├── dashboard.py                     # Streamlit high-contrast dark-mode command dashboard
├── pytest.ini                       # Pytest & HTML report configuration
├── requirements.txt                 # Python dependencies
├── .gitattributes                   # Marks reports/* as linguist-vendored
├── .gitignore
└── README.md
```

## Tech Stack

* **Core Engine:** Python, freezegun, pydantic

* **API Layer:** fastapi, uvicorn

* **Testing & Reporting:** pytest, pytest-html, httpx2

* **Dashboard UI:** streamlit

---

Quick Start

### 1. Install Dependencies
```
pip install -r requirements.txt
```
### 2. Run Automated Test Suite & Generate HTML Report
```
pytest
```
Report will be generated at reports/time_travel_audit_report.html.

### ​3. Launch Streamlit Command Dashboard
```
streamlit run dashboard.py
```
