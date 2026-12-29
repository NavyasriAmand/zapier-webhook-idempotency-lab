CREATE VIEW IF NOT EXISTS v_webhook_outcomes_summary AS
SELECT
    run_id,
    outcome,
    COUNT(*) AS delivery_count
FROM webhook_outcomes
GROUP BY run_id, outcome;
