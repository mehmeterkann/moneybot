SET TIME ZONE 'UTC';

INSERT INTO candles_deneme
SELECT s.sym, '1m', t, 100, 101, 99, 100, 1, t + interval '59 seconds', 1
FROM (VALUES ('BTCUSDT'), ('ETHUSDT')) AS s(sym),
     generate_series('2024-01-01'::timestamptz,
                     '2024-01-01'::timestamptz + interval '199999 minutes',
                     interval '1 minute') AS t;

ANALYZE candles_deneme;
SELECT COUNT(*) FROM candles_deneme;

\echo '--- SORGU 1: symbol + timeframe + zaman araligi ---'
EXPLAIN ANALYZE SELECT * FROM candles_deneme
WHERE symbol = 'BTCUSDT' AND timeframe = '1m'
  AND open_time >= '2024-02-01' AND open_time < '2024-02-02';

\echo '--- SORGU 2: sadece zaman araligi ---'
EXPLAIN ANALYZE SELECT * FROM candles_deneme
WHERE open_time >= '2024-02-01' AND open_time < '2024-02-02';