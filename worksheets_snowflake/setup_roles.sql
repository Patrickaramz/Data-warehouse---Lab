-- Roller
USE ROLE USERADMIN;

CREATE ROLE IF NOT EXISTS flight_reader
  COMMENT = 'Read access to marts for Streamlit';

CREATE ROLE IF NOT EXISTS flight_dlt_writer
  COMMENT = 'Write access to staging for dlt ingestion';

CREATE ROLE IF NOT EXISTS flight_dbt_transformer
  COMMENT = 'Read staging and build models in warehouse and marts via dbt';

-- Rättigheter
USE ROLE SECURITYADMIN;

GRANT USAGE ON WAREHOUSE flight_wh TO ROLE flight_reader;
GRANT USAGE ON WAREHOUSE flight_wh TO ROLE flight_dlt_writer;
GRANT USAGE ON WAREHOUSE flight_wh TO ROLE flight_dbt_transformer;

GRANT USAGE ON DATABASE flight_db TO ROLE flight_reader;
GRANT USAGE ON DATABASE flight_db TO ROLE flight_dlt_writer;
GRANT USAGE ON DATABASE flight_db TO ROLE flight_dbt_transformer;

-- flight_reader: läser marts
GRANT USAGE ON SCHEMA flight_db.marts TO ROLE flight_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA flight_db.marts TO ROLE flight_reader;
GRANT SELECT ON FUTURE TABLES IN SCHEMA flight_db.marts TO ROLE flight_reader;
GRANT SELECT ON ALL VIEWS IN SCHEMA flight_db.marts TO ROLE flight_reader;
GRANT SELECT ON FUTURE VIEWS IN SCHEMA flight_db.marts TO ROLE flight_reader;

-- flight_dlt_writer: laddar till staging
GRANT USAGE ON SCHEMA flight_db.staging TO ROLE flight_dlt_writer;
GRANT CREATE TABLE, CREATE STAGE, CREATE FILE FORMAT ON SCHEMA flight_db.staging TO ROLE flight_dlt_writer;
GRANT INSERT, UPDATE, DELETE, SELECT ON ALL TABLES IN SCHEMA flight_db.staging TO ROLE flight_dlt_writer;
GRANT INSERT, UPDATE, DELETE, SELECT ON FUTURE TABLES IN SCHEMA flight_db.staging TO ROLE flight_dlt_writer;

-- flight_dbt_transformer: läser staging, bygger warehouse och marts
GRANT USAGE ON SCHEMA flight_db.staging TO ROLE flight_dbt_transformer;
GRANT SELECT ON ALL TABLES IN SCHEMA flight_db.staging TO ROLE flight_dbt_transformer;
GRANT SELECT ON FUTURE TABLES IN SCHEMA flight_db.staging TO ROLE flight_dbt_transformer;

GRANT USAGE ON SCHEMA flight_db.warehouse TO ROLE flight_dbt_transformer;
GRANT CREATE TABLE, CREATE VIEW ON SCHEMA flight_db.warehouse TO ROLE flight_dbt_transformer;
GRANT INSERT, UPDATE, DELETE, SELECT ON ALL TABLES IN SCHEMA flight_db.warehouse TO ROLE flight_dbt_transformer;
GRANT INSERT, UPDATE, DELETE, SELECT ON FUTURE TABLES IN SCHEMA flight_db.warehouse TO ROLE flight_dbt_transformer;

GRANT USAGE ON SCHEMA flight_db.marts TO ROLE flight_dbt_transformer;
GRANT CREATE TABLE, CREATE VIEW ON SCHEMA flight_db.marts TO ROLE flight_dbt_transformer;
GRANT INSERT, UPDATE, DELETE, SELECT ON ALL TABLES IN SCHEMA flight_db.marts TO ROLE flight_dbt_transformer;
GRANT INSERT, UPDATE, DELETE, SELECT ON FUTURE TABLES IN SCHEMA flight_db.marts TO ROLE flight_dbt_transformer;

GRANT ROLE flight_reader TO ROLE SYSADMIN;
GRANT ROLE flight_dlt_writer TO ROLE SYSADMIN;
GRANT ROLE flight_dbt_transformer TO ROLE SYSADMIN;

-- Ge mitt eget konto rollerna
USE ROLE USERADMIN;
GRANT ROLE flight_dlt_writer TO USER "payye.karamz";
GRANT ROLE flight_dbt_transformer TO USER "payye.karamz";
GRANT ROLE flight_reader TO USER "payye.karamz";

-- Kolla att allt blev rätt
USE ROLE SECURITYADMIN;
SHOW GRANTS TO ROLE flight_reader;
SHOW GRANTS TO ROLE flight_dlt_writer;
SHOW GRANTS TO ROLE flight_dbt_transformer;
SHOW FUTURE GRANTS IN SCHEMA flight_db.marts;
SHOW GRANTS TO USER "payye.karamz";
