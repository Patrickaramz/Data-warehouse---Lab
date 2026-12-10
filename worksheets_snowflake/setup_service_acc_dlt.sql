USE ROLE USERADMIN;

CREATE USER IF NOT EXISTS extract_loader
  TYPE = SERVICE
  RSA_PUBLIC_KEY = 'MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA0WldHTmHrgW0aufmM2Z3hppwUf7oslJQhEu9AP6d53z46/xWDmsvkDXcoiBkPwe3vRbRyPfTt9KM67AlmY336rh8AzxKImX5tXMKGygHau1BW1xrgwfIuCniFlAoht7hlV1aConTBaoWHpAvcRvfYvlUHwJ/M+fMCVz764utEZ5gjOpEke1dHIm9mjNeg7G3aIyUnIampxAFzae6+BS6wAChRTD3ZRqikHD73HZ+mc+9sADePhsHmxofKtDSFKQgtKnIZXtEzWwjQs86bKOgD7MEN939EFDTc9getGfBlJ83Dzg2uazw+DpDXL1HvPQKHjDfmiT4ij802CgDBJI02wIDAQAB'
  DEFAULT_ROLE = flight_dlt_writer
  DEFAULT_WAREHOUSE = flight_wh
  DEFAULT_NAMESPACE = flight_db.staging
  COMMENT = 'Service user for dlt pipeline';

DESC USER extract_loader;

-- Ge servicekontot dlt-rollen
GRANT ROLE flight_dlt_writer TO USER extract_loader;

-- Kolla att allt blev rätt
USE ROLE SECURITYADMIN;
SHOW GRANTS TO USER extract_loader;
