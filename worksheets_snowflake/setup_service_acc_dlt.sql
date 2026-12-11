USE ROLE USERADMIN;

CREATE USER IF NOT EXISTS extract_loader
  TYPE = SERVICE
  RSA_PUBLIC_KEY = '<YOUR_PUBLIC_KEY_STRING_HERE>'
  DEFAULT_ROLE = flight_dlt_writer
  DEFAULT_WAREHOUSE = flight_wh
  DEFAULT_NAMESPACE = flight_db.staging
  COMMENT = 'Service user for dlt pipeline';

DESC USER extract_loader;

-- Ge servicekontot dlt rollen
GRANT ROLE flight_dlt_writer TO USER extract_loader;

-- Kolla att allt blev rätt
USE ROLE SECURITYADMIN;
SHOW GRANTS TO USER extract_loader;
