# Databricks notebook source
# MAGIC %md
# MAGIC # Delivery Bronze Loader
# MAGIC 
# MAGIC Loads all CSV files (deliveries and restaurants) from the `workspace.default.delivery_data` volume into a single bronze table `workspace.default.delivery_bronze`. Run each cell top to bottom after your CSVs are uploaded to the volume.

# COMMAND ----------

%sql
-- Create the bronze table from every CSV in the volume.
-- read_files auto-infers the schema; header => true treats the first row as column names.
CREATE OR REPLACE TABLE workspace.default.delivery_bronze AS
SELECT * FROM read_files(
  '/Volumes/workspace/default/delivery_data/*.csv',
  format => 'csv',
  header => true
);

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