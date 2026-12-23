"""Reconcile a closed settlement batch. All amounts are integer paise."""
import csv
import json
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sample():
    rng = random.Random(42)
    orders, credits = [], []
    for n in range(10000):
        ref = f"TX{n:05}"
        channel = rng.choice(["Card", "UPI", "Wallet"])
        gross = rng.randint(10000, 500000)
        fee = (gross * {"Card": 180, "UPI": 0, "Wallet": 100}[channel] + 5000) // 10000
        orders.append((ref, channel, gross, fee))
        net = gross - fee
        event = rng.randrange(1000)
        if event < 8:
            continue
        if event < 13:
            credits.append((ref, net))
        elif event < 20 or (channel == "Card" and event < 55):
            net -= 500
        elif event < 24:
            net += 250
        credits.append((ref, net))
    return orders, credits + [(f"EXT{i}", 120000) for i in range(12)]


def reconcile(orders, credits):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE orders(id TEXT PRIMARY KEY NOT NULL, channel TEXT NOT NULL,
        gross INTEGER NOT NULL CHECK(gross>0), fee INTEGER NOT NULL CHECK(fee BETWEEN 0 AND gross)) STRICT;
        CREATE TABLE bank(id TEXT NOT NULL, net INTEGER NOT NULL CHECK(net>=0)) STRICT;
    """)
    db.executemany("INSERT INTO orders VALUES(?,?,?,?)", orders)
    db.executemany("INSERT INTO bank VALUES(?,?)", credits)
    db.row_factory = sqlite3.Row
    rows = [dict(r) for r in db.execute((ROOT / "reconcile.sql").read_text())]
    db.close()
    return rows


def main():
    orders, credits = sample()
    rows = reconcile(orders, credits)
    assert sum(r["actual"] for r in rows) == sum(v for _, v in credits)
    assert sum(r["expected"] for r in rows) == sum(g-f for _, _, g, f in orders)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    for name, header, data in [
        ("orders", ["id", "channel", "gross", "fee"], orders),
        ("bank", ["id", "net"], credits),
        ("ledger", list(rows[0]), [r.values() for r in rows]),
    ]:
        with (out / (name + ".csv")).open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(data)
    template = (ROOT / "template.html").read_text(encoding="utf8")
    cases = [r for r in rows if r["status"] != "Matched"]
    html = template.replace("DATA_HERE", json.dumps(cases)).replace("COUNT_HERE", str(len(orders)))
    (out / "dashboard.html").write_text(html, encoding="utf8")
    print(len(cases), "exceptions. Open output/dashboard.html")


if __name__ == "__main__":
    main()
