-- servicekonto för dbt, kör efter setup_roles.sql
-- klistra in publika nyckeln från rsa_key.pub (utan BEGIN/END-raderna)

USE ROLE USERADMIN;

CREATE USER IF NOT EXISTS transformer
  TYPE = SERVICE
  RSA_PUBLIC_KEY = '<YOUR_PUBLIC_KEY_STRING_HERE>'
  DEFAULT_ROLE = flight_dbt_transformer
  DEFAULT_WAREHOUSE = flight_wh
  DEFAULT_NAMESPACE = flight_db.warehouse
  COMMENT = 'Service user for dbt';

DESC USER transformer;

GRANT ROLE flight_dbt_transformer TO USER transformer;

USE ROLE SECURITYADMIN;
SHOW GRANTS TO USER transformer;
