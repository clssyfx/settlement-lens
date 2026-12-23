# Settlement Lens

**Payment reconciliation for a finance operations team** · Python / SQLite / JavaScript

A merchant expects one credit per completed order after processing fees. Which payments need investigation before the team closes the batch?

[Download the interactive demo](https://github.com/clssyfx/settlement-lens/raw/refs/heads/main/demo.html) and open it locally in a browser. All records are synthetic. No sign-in or server required.

## What the batch reveals

| Measure | Result |
| --- | ---: |
| Orders matched exactly once | 9,644 of 10,000 |
| Orders requiring review | 356 |
| Additional bank-only references | 12 |
| Total shortfall | ₹1,81,464.72 |
| Total surplus | ₹1,43,604.96 |
| Net difference | −₹37,859.76 |

The net figure hides offsetting discrepancies. Review the 79 missing credits first. They account for ₹1,80,539.72 of the shortfall. Check batch cutoffs and trace bank references before escalating.

Filter by **Short** and **Card**. Of 185 short credits, 144 are card payments, each ₹5 below expectation. Compare the processor fee schedule with individual statements. The generator deliberately plants this pattern. The data alone cannot establish the cause.

For the 51 references with multiple credits, check for split settlements before treating them as duplicates. Investigate the 41 excess credits and 12 unlinked credits separately.

## Reproduce the analysis

Run from the project folder with Python 3.12 and SQLite 3.37+ using only the standard library.

```sh
python main.py
python -m unittest -v
```

Open output/dashboard.html. Filter by issue or payment channel, search a reference, and export the selected cases. The demo is a snapshot of this run.

- **main.py** creates a seeded batch, loads SQLite and checks both source totals.
- **reconcile.sql** aggregates credits before joining the union of references. This keeps bank-only items visible and avoids counting expected receipts twice.
- **output/orders.csv** contains the order ID, channel, gross amount and simulated fee. **output/bank.csv** records each credit separately.
- **output/ledger.csv** contains one row per reference, including matches. Import into Excel or Power BI and divide monetary columns by 100 to convert integer paise to rupees. Delta equals actual minus expected.

## Scope

One currency, a closed batch, and exact reference matching. Missing means absent from this batch. Multiple postings take precedence over amount differences, with the delta retained. Refunds, chargebacks, fuzzy matching and settlement timing are outside this demo. Use synthetic inputs only.
