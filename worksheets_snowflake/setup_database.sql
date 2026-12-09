-- Warehouse, databas och scheman
USE ROLE SYSADMIN;

CREATE WAREHOUSE IF NOT EXISTS flight_wh
  WITH WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE
  COMMENT = 'Warehouse for flight punctuality analytics';

CREATE DATABASE IF NOT EXISTS flight_db;
CREATE SCHEMA IF NOT EXISTS flight_db.staging;
CREATE SCHEMA IF NOT EXISTS flight_db.warehouse;
CREATE SCHEMA IF NOT EXISTS flight_db.marts;

SHOW SCHEMAS IN DATABASE flight_db;
