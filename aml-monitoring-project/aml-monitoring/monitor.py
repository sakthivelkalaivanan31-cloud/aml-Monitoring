"""Checks customer records, flags CTR and structuring cases, and writes an Excel report."""
import sqlite3
import pandas as pd

AS_OF = "2026-03-31"        # review date
CTR_LIMIT = 10000           # report when same-day cash is MORE than this (US rule)
NEAR_LIMIT = 9000           # our own assumption for "just under the limit"

db = sqlite3.connect(":memory:")
pd.read_csv("customers.csv", dtype=str).fillna("").to_sql("customers", db, index=False)
pd.read_csv("transactions.csv").to_sql("transactions", db, index=False)

def query(sql):
    return pd.read_sql(sql, db)

# 1. Customer record checks (KYC)
quality = query(f"""
    SELECT customer_id, 'Missing address' AS issue FROM customers WHERE address = ''
    UNION ALL SELECT customer_id, 'Missing ID number' FROM customers WHERE id_number = ''
    UNION ALL SELECT customer_id, 'Expired ID' FROM customers WHERE id_expiry < '{AS_OF}'
    ORDER BY customer_id""")

# 2. CTR review: cash in and cash out are totalled separately, per customer per day
ctr = query(f"""
    SELECT customer_id, txn_date, type, COUNT(*) AS transactions, SUM(amount) AS total_cash
    FROM transactions
    WHERE type IN ('cash_deposit', 'cash_withdrawal')
    GROUP BY customer_id, txn_date, type
    HAVING SUM(amount) > {CTR_LIMIT}
    ORDER BY txn_date""")

# 3. Possible structuring: 3 or more near-limit cash deposits within 7 days
near = query(f"""
    SELECT customer_id, txn_date, amount FROM transactions
    WHERE type = 'cash_deposit' AND amount BETWEEN {NEAR_LIMIT} AND {CTR_LIMIT}
    ORDER BY customer_id, txn_date""")
near["txn_date"] = pd.to_datetime(near["txn_date"])
alerts = []
for cust, group in near.groupby("customer_id"):
    for first in group["txn_date"]:
        window = group[(group["txn_date"] >= first) & (group["txn_date"] <= first + pd.Timedelta(days=6))]
        if len(window) >= 3:
            total = window["amount"].sum()
            alerts.append({"customer_id": cust, "from": str(first.date()),
                           "to": str(window["txn_date"].max().date()),
                           "deposits": len(window), "total": total,
                           "escalation_note": f"{len(window)} cash deposits totalling {total:,.0f}, each just "
                                              f"under {CTR_LIMIT:,}. Escalate to AML analyst for review.",
                           "status": "Open"})
            break
alerts = pd.DataFrame(alerts)

summary = pd.DataFrame({
    "measure": ["Customers checked", "Transactions checked", "Record issues",
                "CTR cases to prepare", "Structuring alerts to escalate"],
    "count": [len(query("SELECT * FROM customers")), len(query("SELECT * FROM transactions")),
              len(quality), len(ctr), len(alerts)]})

with pd.ExcelWriter("aml_report.xlsx", engine="openpyxl") as xl:
    for sheet, df in [("Summary", summary), ("Record Issues", quality),
                      ("CTR Review", ctr), ("Escalations", alerts)]:
        df.to_excel(xl, sheet_name=sheet, index=False)
        ws = xl.sheets[sheet]
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value)) for c in col) + 3, 90)
print(summary.to_string(index=False))
