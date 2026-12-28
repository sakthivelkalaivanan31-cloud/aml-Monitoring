"""Creates made-up customer and transaction data with some problems planted on purpose."""
import random
from datetime import date, timedelta
import pandas as pd

random.seed(42)
START = date(2026, 1, 1)

customers = []
for i in range(1, 201):
    customers.append({"customer_id": f"C{i:03}", "name": f"Customer {i:03}",
                      "id_number": f"ID{100000 + i}",
                      "id_expiry": str(date(2028, 1, 1) + timedelta(days=random.randint(0, 700))),
                      "address": f"{random.randint(1, 999)} Sample Street"})
for i in range(0, 8):
    customers[i]["address"] = ""                    # missing address
for i in range(8, 14):
    customers[i]["id_expiry"] = "2025-06-30"        # expired ID
for i in range(14, 17):
    customers[i]["id_number"] = ""                  # missing ID

txns = []
def add(cust, day, amount, kind):
    txns.append({"txn_id": f"T{len(txns) + 1:05}", "customer_id": cust,
                 "txn_date": str(START + timedelta(days=day)), "amount": amount, "type": kind})

kinds = ["cash_deposit", "cash_withdrawal", "transfer", "card"]
for _ in range(3000):                               # normal activity
    add(f"C{random.randint(1, 200):03}", random.randint(0, 89),
        round(random.uniform(20, 3000), 2), random.choice(kinds))
for i in range(20, 30):                             # one large cash deposit
    add(f"C{i:03}", random.randint(0, 89), random.randint(10500, 25000), "cash_deposit")
for i in range(30, 35):                             # two deposits on one day, over 10,000 together
    day = random.randint(0, 89)
    add(f"C{i:03}", day, 6000, "cash_deposit")
    add(f"C{i:03}", day, 5500, "cash_deposit")
for i in range(40, 46):                             # repeated deposits just under 10,000
    day = random.randint(0, 80)
    for k in range(3):
        add(f"C{i:03}", day + k * 2, random.randint(9000, 9900), "cash_deposit")

pd.DataFrame(customers).to_csv("customers.csv", index=False)
pd.DataFrame(txns).to_csv("transactions.csv", index=False)
print(len(customers), "customers and", len(txns), "transactions created")
