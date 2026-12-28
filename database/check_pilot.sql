-- Run against the intended deployment as the API role in a fresh SQL session.
-- Metadata only. A missing table or privilege fails its check.
BEGIN TRANSACTION READ ONLY;
SET LOCAL statement_timeout = '8s';
SET LOCAL lock_timeout = '2s';

SELECT current_setting('transaction_read_only') = 'on' AS read_only,
       EXISTS (SELECT FROM pg_extension WHERE extname = 'postgis') AS postgis,
       EXISTS (
         SELECT FROM pg_index
         WHERE indexrelid = to_regclass('public.one_active_arrival_booking')
           AND indisvalid AND indisunique
       ) AS unique_active_booking;

WITH required(name) AS (
  VALUES ('profiles'), ('passenger_requests'), ('drivers'), ('vehicles'),
         ('ride_groups'), ('ride_members'), ('driver_offers'), ('trip_events'),
         ('provider_usage'), ('taxi_pool'), ('taxi_pool_attempt'),
         ('taxi_pool_block'), ('taxi_pool_report'), ('kootu_migrations')
)
SELECT r.name, c.oid IS NOT NULL AS present,
       COALESCE(c.relrowsecurity, false) AS rls_enabled,
       COALESCE(has_table_privilege(current_user, c.oid, 'SELECT'), false) AS can_read
FROM required r
LEFT JOIN pg_class c ON c.oid = to_regclass('public.' || r.name)
ORDER BY r.name;

WITH required(name) AS (
  VALUES ('profile_id'), ('ticket'), ('request_id'), ('terminal'), ('destination'),
         ('seats'), ('bags'), ('women_only'), ('created_at'), ('expires'),
         ('pair'), ('proposal_id'), ('expected_parties'), ('accepted'), ('signal')
)
SELECT name AS missing_pool_column
FROM required
EXCEPT SELECT column_name::text FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'taxi_pool';

-- These roles should not have direct access to passenger matching data.
SELECT r.rolname, c.relname,
       has_table_privilege(r.oid, c.oid, 'SELECT,INSERT,UPDATE,DELETE') AS unexpected_access
FROM pg_roles r CROSS JOIN pg_class c
WHERE r.rolname IN ('anon','authenticated')
  AND c.relnamespace = 'public'::regnamespace
  AND c.relname IN ('taxi_pool','taxi_pool_attempt','taxi_pool_report','taxi_pool_block');

ROLLBACK;
