# AML Transaction Monitoring and Data Verification

A learning project on **made-up data**. It is not a real compliance system.

## What it does
1. Checks customer records for missing address, missing ID and expired ID.
2. Flags same-day cash totals over $10,000 for a Currency Transaction Report (CTR).
3. Flags possible structuring: 3+ cash deposits of $9,000-$10,000 within 7 days.
4. Writes `aml_report.xlsx` with a summary, record issues, CTR cases and escalation notes.

## Run it
    pip install pandas openpyxl
    python generate_data.py
    python monitor.py

## Questions to be ready for
- **What is a CTR?** A report a US financial institution files for cash transactions over $10,000 in a day.
- **What is structuring?** Splitting cash into smaller amounts to avoid that report.
- **CTR or SAR?** A CTR depends on the amount. A Suspicious Activity Report (SAR) depends on suspicious behaviour.
- **Does an alert prove wrongdoing?** No. An analyst reviews it first.
- **Why $9,000?** It is an assumption chosen for this project, not a legal rule.
- **Limitations?** Simulated data, simple rules, no false-positive measurement.
