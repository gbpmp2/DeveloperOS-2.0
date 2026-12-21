-- Disposable PostgreSQL integration test. Never run on an existing product database.
BEGIN;
CREATE ROLE daybook_app NOLOGIN NOSUPERUSER NOBYPASSRLS;
CREATE TABLE daybook (
  tenant text NOT NULL, request_id text NOT NULL, reference text NOT NULL,
  cents integer NOT NULL CHECK (cents <> 0),
  PRIMARY KEY (tenant, request_id)
);
ALTER TABLE daybook ENABLE ROW LEVEL SECURITY;
ALTER TABLE daybook FORCE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON daybook
  USING (tenant = current_setting('app.tenant', true))
  WITH CHECK (tenant = current_setting('app.tenant', true));
GRANT SELECT, INSERT ON daybook TO daybook_app;
SET LOCAL ROLE daybook_app;
SET LOCAL app.tenant = 'cedar';
INSERT INTO daybook VALUES ('cedar','same','Invoice',8000);
SET LOCAL app.tenant = 'elm';
INSERT INTO daybook VALUES ('elm','same','Invoice',1000);
DO $$
BEGIN
  IF (SELECT count(*) FROM daybook) <> 1 OR (SELECT sum(cents) FROM daybook) <> 1000 THEN
    RAISE EXCEPTION 'incorrect workspace visibility';
  END IF;
  BEGIN
    INSERT INTO daybook VALUES ('cedar','other','Blocked',500);
    RAISE EXCEPTION 'cross-workspace write accepted';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;
ROLLBACK;
