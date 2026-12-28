-- Apply after 202612270001_taxi_pool.sql before serving the new matching API.
ALTER TABLE taxi_pool
    ALTER COLUMN expires TYPE bigint,
    ALTER COLUMN signal DROP NOT NULL,
    ALTER COLUMN signal DROP DEFAULT,
    ADD COLUMN request_id varchar(36),
    ADD COLUMN women_only boolean NOT NULL DEFAULT false,
    ADD COLUMN created_at bigint,
    ADD COLUMN proposal_id varchar(36),
    ADD COLUMN expected_parties smallint NOT NULL DEFAULT 1
        CHECK (expected_parties BETWEEN 1 AND 4);

-- Walking used to be assumed. Require a fresh explicit signal after the upgrade.
UPDATE taxi_pool SET signal = NULL WHERE signal = 'walking';

-- A legacy pair's shared revision must not reveal the private meeting-code source.
UPDATE taxi_pool
SET created_at = expires - CASE WHEN pair IS NULL THEN 1200 WHEN accepted THEN 1800 ELSE 180 END;
WITH revisions AS MATERIALIZED (
    SELECT group_key, gen_random_uuid()::text AS revision
    FROM (SELECT DISTINCT pair AS group_key FROM taxi_pool WHERE pair IS NOT NULL) groups
)
UPDATE taxi_pool p
SET proposal_id = r.revision, expected_parties = 2
FROM revisions r WHERE p.pair = r.group_key;

ALTER TABLE taxi_pool
    ALTER COLUMN created_at SET NOT NULL,
    ADD CONSTRAINT taxi_pool_signals CHECK (signal IN ('walking', 'here', 'delayed')),
    ADD CONSTRAINT taxi_pool_consent CHECK (
        (pair IS NULL AND proposal_id IS NULL AND expected_parties = 1 AND NOT accepted)
        OR (pair IS NOT NULL AND proposal_id IS NOT NULL AND expected_parties > 1)
    );
CREATE INDEX ix_taxi_pool_queue ON taxi_pool (terminal, destination, women_only, expires);

CREATE TABLE taxi_pool_attempt (
    profile_id varchar(36) REFERENCES profiles(id) ON DELETE CASCADE,
    request_id varchar(36),
    expires bigint NOT NULL,
    PRIMARY KEY(profile_id, request_id)
);
CREATE INDEX ix_taxi_pool_attempt_expiry ON taxi_pool_attempt(expires);

CREATE TABLE taxi_pool_report (
    id varchar(36) PRIMARY KEY,
    reporter_id varchar(36) NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    reason text NOT NULL CHECK (reason IN ('unsafe','spam','no_show')),
    created_at bigint NOT NULL,
    status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','reviewed')),
    reviewed_at bigint,
    reviewed_by varchar(36) REFERENCES profiles(id) ON DELETE SET NULL,
    CHECK ((status = 'open') = (reviewed_at IS NULL))
);
CREATE INDEX ix_taxi_pool_report_status ON taxi_pool_report(status, created_at DESC, id);

CREATE TABLE taxi_pool_block (
    reporter_id varchar(36) REFERENCES profiles(id) ON DELETE CASCADE,
    reported_id varchar(36) REFERENCES profiles(id) ON DELETE CASCADE,
    report_id varchar(36) REFERENCES taxi_pool_report(id) ON DELETE SET NULL,
    PRIMARY KEY(reporter_id, reported_id),
    CHECK (reporter_id <> reported_id)
);
CREATE INDEX ix_taxi_pool_block_reverse ON taxi_pool_block(reported_id, reporter_id);
CREATE INDEX ix_taxi_pool_block_report ON taxi_pool_block(report_id);

ALTER TABLE taxi_pool_attempt ENABLE ROW LEVEL SECURITY;
ALTER TABLE taxi_pool_report ENABLE ROW LEVEL SECURITY;
ALTER TABLE taxi_pool_block ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON taxi_pool_attempt, taxi_pool_report, taxi_pool_block FROM PUBLIC;
