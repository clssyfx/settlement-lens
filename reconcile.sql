-- Aggregate before joining so repeated credits never inflate expected receipts.
WITH credits AS (
  SELECT id, COUNT(*) AS entries, SUM(net) AS received
  FROM bank GROUP BY id
), refs AS (
  SELECT id FROM orders UNION SELECT id FROM credits
), ledger AS (
  SELECT id, COALESCE(channel,'Unknown') AS channel,
         COALESCE(gross-fee,0) AS expected, COALESCE(received,0) AS actual,
         COALESCE(entries,0) AS postings,
         CASE WHEN gross IS NULL THEN 'Unlinked'
              WHEN entries IS NULL THEN 'Missing'
              WHEN entries > 1 THEN 'Multiple credits'
              WHEN received < gross-fee THEN 'Short'
              WHEN received > gross-fee THEN 'Excess'
              ELSE 'Matched' END AS status
  FROM refs LEFT JOIN orders USING(id) LEFT JOIN credits USING(id)
)
SELECT *, actual-expected AS delta FROM ledger
ORDER BY ABS(actual-expected) DESC, id;
