OPTIONS (SKIP=1)
LOAD DATA
CHARACTERSET AL32UTF8
INFILE 'data/processed/customer_segments.csv'
APPEND
INTO TABLE CUSTOMER_SEGMENTS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  customer_id       INTEGER EXTERNAL,
  country           CHAR(60),
  recency           INTEGER EXTERNAL,
  frequency         INTEGER EXTERNAL,
  monetary          DECIMAL EXTERNAL,
  r_score           INTEGER EXTERNAL,
  f_score           INTEGER EXTERNAL,
  m_score           INTEGER EXTERNAL,
  rfm_score         CHAR(3),
  rfm_total         INTEGER EXTERNAL,
  customer_segment  CHAR(30),
  revenue_share_pct DECIMAL EXTERNAL,
  churn_status      CHAR(20),
  inactivity_bucket CHAR(20)
)
