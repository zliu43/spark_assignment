# Databricks notebook source
# MAGIC %md
# MAGIC # Publish Daily Report
# MAGIC 
# MAGIC Writes the latest day's per-cuisine revenue results from the gold view into the `daily_report` table. Runs only when the quality gate passes.

# COMMAND ----------

from pyspark.sql import functions as F

gold = spark.read.table("workspace.default.daily_revenue_by_cuisine")

# The most recent day in the gold view is the day this run just processed.
report_date = gold.agg(F.max("delivery_date").alias("d")).first().d

spark.sql("""
  CREATE TABLE IF NOT EXISTS workspace.default.daily_report (
    report_date DATE,
    cuisine STRING,
    delivery_count BIGINT,
    total_revenue DOUBLE
  )
""")

# Replace this day's rows so re-runs don't duplicate them, then write.
(gold
  .where(F.col("delivery_date") == F.lit(report_date))
  .select(
    F.col("delivery_date").alias("report_date"),
    "cuisine",
    "delivery_count",
    "total_revenue",
  )
  .write
  .mode("overwrite")
  .option("replaceWhere", f"report_date = DATE '{report_date}'")
  .saveAsTable("workspace.default.daily_report")
)

published = (
  spark.read.table("workspace.default.daily_report")
  .where(F.col("report_date") == F.lit(report_date))
  .count()
)
print(f"Published {published} cuisine rows for {report_date} to workspace.default.daily_report")