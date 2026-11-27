OPTIONS (SKIP=1)
LOAD DATA
CHARACTERSET AL32UTF8
INFILE 'data/processed/customer_rfm.csv'
APPEND
INTO TABLE CUSTOMER_RFM
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  customer_id         INTEGER EXTERNAL,
  country             CHAR(60),
  snapshot_date       DATE "YYYY-MM-DD",
  first_purchase_date DATE "YYYY-MM-DD HH24:MI:SS",
  last_purchase_date  DATE "YYYY-MM-DD HH24:MI:SS",
  recency             INTEGER EXTERNAL,
  frequency           INTEGER EXTERNAL,
  monetary            DECIMAL EXTERNAL,
  total_transactions  INTEGER EXTERNAL,
  total_quantity      INTEGER EXTERNAL,
  r_score             INTEGER EXTERNAL,
  f_score             INTEGER EXTERNAL,
  m_score             INTEGER EXTERNAL,
  rfm_score           CHAR(3),
  rfm_total           INTEGER EXTERNAL
)
