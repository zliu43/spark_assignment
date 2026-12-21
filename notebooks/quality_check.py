# Databricks notebook source
# Computes the share of rows dropped by the silver layer's expectations and
# sets a task value so downstream job tasks can branch on quality_status.
num_after_drop = spark.sql("SELECT COUNT(*) FROM workspace.default.deliveries_silver").first()[0] 
num_original = spark.sql("SELECT COUNT(*) FROM workspace.default.delivery_bronze").first()[0] 
num_dropped = num_original- num_after_drop
   

dropped_share = num_dropped / num_original

if dropped_share > 0.05:
    dbutils.jobs.taskValues.set(key="quality_status", value="FAIL")
else:
    dbutils.jobs.taskValues.set(key="quality_status", value="PASS")