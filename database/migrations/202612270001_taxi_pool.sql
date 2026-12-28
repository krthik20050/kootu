CREATE TABLE taxi_pool (
    profile_id varchar(36) PRIMARY KEY REFERENCES profiles(id) ON DELETE CASCADE,
    ticket varchar(36) UNIQUE NOT NULL,
    terminal text NOT NULL,
    destination text NOT NULL,
    seats integer NOT NULL CHECK (seats BETWEEN 1 AND 3),
    bags integer NOT NULL CHECK (bags BETWEEN 0 AND 3),
    expires integer NOT NULL,
    pair varchar(36),
    accepted boolean NOT NULL DEFAULT false,
    signal text NOT NULL DEFAULT 'walking'
);
ALTER TABLE taxi_pool ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON taxi_pool FROM PUBLIC;
CREATE INDEX ix_taxi_pool_pair ON taxi_pool(pair);
CREATE INDEX ix_taxi_pool_expires ON taxi_pool(expires);
