-- Servicekonto för streamlit, kör efter setup_roles.sql
-- klistra in publika nyckeln från rsa_key.pub

USE ROLE USERADMIN;

CREATE USER IF NOT EXISTS reporter
TYPE = SERVICE
RSA_PUBLIC_KEY = '<YOUR_PUBLIC_KEY>'
DEFAULT_ROLE = flight_reader
DEFAULT_WAREHOUSE = flight_wh
DEFAULT_NAMESPACE = flight_db.marts
COMMENT = 'Service user for streamlit';

DESC USER reporter;

GRANT ROLE flight_reader TO USER reporter;

USE ROLE SECURITYADMIN;
SHOW GRANTS TO USER reporter;