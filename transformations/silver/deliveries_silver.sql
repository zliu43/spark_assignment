-- Silver layer: clean and validate delivery events from bronze.
-- Quality rules:
--   * drop rows with a non-positive order amount or a missing courier_id
--   * warn (keep row) when delivered_ts is earlier than order_ts (impossible);
--     rows with a null delivered_ts (e.g. cancelled deliveries) are allowed
CREATE OR REFRESH STREAMING TABLE deliveries_silver (
  CONSTRAINT valid_order_amount EXPECT (order_amount > 0) ON VIOLATION DROP ROW,
  CONSTRAINT valid_courier_id EXPECT (courier_id IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT delivered_after_ordered EXPECT (delivered_ts IS NULL OR delivered_ts >= order_ts)
)
COMMENT 'Validated delivery events; drops rows with bad amounts or missing couriers, warns on impossible delivery timestamps'
AS SELECT
  delivery_id,
  order_ts,
  delivered_ts,
  restaurant_id,
  courier_id,
  city,
  distance_km,
  order_amount,
  tip_amount,
  status
FROM STREAM(workspace.default.delivery_bronze)
WHERE delivery_id IS NOT NULL;