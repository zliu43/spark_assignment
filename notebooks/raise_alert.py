# Databricks notebook source
# MAGIC %md
# MAGIC # Raise Quality Alert
# MAGIC 
# MAGIC Records a quality failure row in the `quality_alerts` table and then fails the task so the job run is marked FAILED. Runs only when the quality gate does not pass.

# COMMAND ----------

# Re-derive the quality metrics that caused this alert.
bronze_rows = spark.sql("SELECT COUNT(*) AS c FROM workspace.default.delivery_bronze").first().c
silver_rows = spark.sql("SELECT COUNT(*) AS c FROM workspace.default.deliveries_silver").first().c
num_dropped = bronze_rows - silver_rows
dropped_share = num_dropped / bronze_rows if bronze_rows else 0.0

quality_status = dbutils.jobs.taskValues.get(taskKey="quality_check", key="quality_status")

spark.sql("""
  CREATE TABLE IF NOT EXISTS workspace.default.quality_alerts (
    alert_ts TIMESTAMP,
    quality_status STRING,
    bronze_rows BIGINT,
    silver_rows BIGINT,
    dropped_rows BIGINT,
    dropped_share DOUBLE
  )
""")

spark.sql(f"""
  INSERT INTO workspace.default.quality_alerts
  VALUES (current_timestamp(), '{quality_status}', {bronze_rows}, {silver_rows}, {num_dropped}, {dropped_share})
""")

# Fail this task so the job run is marked FAILED and the alert is visible.
raise RuntimeError(
    f"Quality check FAILED: {num_dropped} of {bronze_rows} rows dropped "
    f"({dropped_share:.2%} exceeds the 5% threshold)"
)