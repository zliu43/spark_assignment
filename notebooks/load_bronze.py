# Databricks notebook source
# MAGIC %md
# MAGIC # Delivery Bronze Loader
# MAGIC 
# MAGIC Loads **one delivery CSV at a time** from the `workspace.default.delivery_data` volume into `workspace.default.delivery_bronze`. Pick the file with the "Delivery CSV file" parameter, then run the cells top to bottom. The table is created from the first file loaded; every later run appends only the chosen file, and a file is never loaded twice (tracked via the `source_file` column).
# MAGIC 
# MAGIC The restaurants dimension (`restaraunts`) is still loaded in full from all of its CSVs, as before.

# COMMAND ----------

# Recreates the notebook's "Delivery CSV file" dropdown parameter when this source file is run.
dbutils.widgets.dropdown(
    "file_name",
    "deliveries_2026-12-01.csv",
    [
        "deliveries_2026-12-01.csv",
        "deliveries_2026-12-02.csv",
        "deliveries_2026-12-03.csv",
        "deliveries_2026-12-04.csv",
        "deliveries_2026-12-05.csv",
        "deliveries_2026-12-06.csv",
        "deliveries_2026-12-07.csv",
    ],
    "Delivery CSV file",
)

# COMMAND ----------

%sql
-- Load ONE delivery CSV into bronze. Pick the file with the "Delivery CSV file" parameter.
-- First run creates the table from that file; later runs append the chosen file only,
-- and a file is never loaded twice (guarded by source_file).
CREATE TABLE IF NOT EXISTS workspace.default.delivery_bronze AS
SELECT *, _metadata.file_name AS source_file
FROM read_files(
  concat('/Volumes/workspace/default/delivery_data/', :file_name),
  format => 'csv',
  header => true
);

INSERT INTO workspace.default.delivery_bronze
SELECT *, _metadata.file_name AS source_file
FROM read_files(
  concat('/Volumes/workspace/default/delivery_data/', :file_name),
  format => 'csv',
  header => true
)
WHERE :file_name NOT IN (SELECT DISTINCT source_file FROM workspace.default.delivery_bronze);

# COMMAND ----------

%sql
-- Create the bronze table from every CSV in the volume.
-- read_files auto-infers the schema; header => true treats the first row as column names.
CREATE OR REPLACE TABLE workspace.default.restaraunts  AS
SELECT * FROM read_files(
  '/Volumes/workspace/default/restaurant_data/*.csv',
  format => 'csv',
  header => true
);

# COMMAND ----------

%sql
-- Sanity check: row count and a preview of what was loaded.
SELECT count(*) AS row_count FROM workspace.default.delivery_bronze;

SELECT * FROM workspace.default.delivery_bronze LIMIT 20;

# COMMAND ----------

%sql
-- Sanity check: row count and a preview of what was loaded.
SELECT count(*) AS row_count FROM workspace.default.restaraunts;

SELECT * FROM workspace.default.restaraunts LIMIT 20;