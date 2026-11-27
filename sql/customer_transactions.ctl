OPTIONS (SKIP=1)
LOAD DATA
CHARACTERSET AL32UTF8
INFILE 'data/processed/cleaned_transactions.csv'
APPEND
INTO TABLE CUSTOMER_TRANSACTIONS
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
  invoice_no   CHAR(20),
  stock_code   CHAR(30),
  description  CHAR(150),
  quantity     INTEGER EXTERNAL,
  invoice_date DATE "YYYY-MM-DD HH24:MI:SS",
  unit_price   DECIMAL EXTERNAL,
  customer_id  INTEGER EXTERNAL,
  country      CHAR(60),
  revenue      DECIMAL EXTERNAL
)
