-- Validation: Check for orphan user_ids and transactions occurring before a user's signup_date
SELECT 
    t.txn_id,
    t.user_id,
    u.signup_date,
    t.txn_date,
    CASE 
        WHEN u.user_id IS NULL THEN 'Orphan User ID'
        WHEN t.txn_date < u.signup_date THEN 'Transaction Before Signup'
        ELSE 'Valid'
    END AS issue_type
FROM transactions t
LEFT JOIN users u ON t.user_id = u.user_id
WHERE u.user_id IS NULL 
   OR t.txn_date < u.signup_date;


-- Question (a): What is the total revenue, transaction count, and average transaction value (ATV) by product?
SELECT 
    product,
    COUNT(txn_id) AS txn_count,
    SUM(amount) AS total_revenue,
    ROUND(AVG(amount), 2) AS avg_transaction_value
FROM transactions
GROUP BY product
ORDER BY total_revenue DESC;


-- Question (b): What are the monthly active users (MAU) and total transaction volume by month?
SELECT 
    SUBSTR(txn_date, 1, 7) AS txn_month,
    COUNT(DISTINCT user_id) AS mau,
    COUNT(txn_id) AS txn_count,
    SUM(amount) AS total_revenue
FROM transactions
GROUP BY txn_month
ORDER BY txn_month ASC;


-- Question (c): How do counties rank by total revenue and revenue per active user?
SELECT 
    u.county,
    COUNT(DISTINCT u.user_id) AS active_users,
    COUNT(t.txn_id) AS txn_count,
    SUM(t.amount) AS total_revenue,
    ROUND(SUM(t.amount) * 1.0 / COUNT(DISTINCT u.user_id), 2) AS revenue_per_active_user
FROM users u
JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.county
ORDER BY total_revenue DESC;


-- Question (d): How does each acquisition channel perform in terms of total signups, activation rate, and total revenue?
SELECT 
    u.acquisition_channel,
    COUNT(DISTINCT u.user_id) AS total_signups,
    COUNT(DISTINCT t.user_id) AS active_users,
    ROUND(COUNT(DISTINCT t.user_id) * 100.0 / COUNT(DISTINCT u.user_id), 2) AS activation_rate_pct,
    COALESCE(SUM(t.amount), 0) AS total_revenue
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.acquisition_channel
ORDER BY total_revenue DESC;


-- Question (e): Who are the top 10 highest-spending users, along with their county, acquisition channel, and transaction count?
SELECT 
    u.user_id,
    u.county,
    u.acquisition_channel,
    COUNT(t.txn_id) AS txn_count,
    SUM(t.amount) AS total_spend
FROM users u
JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.user_id, u.county, u.acquisition_channel
ORDER BY total_spend DESC
LIMIT 10;


-- Question (f): Which products have more than 2,000 transactions and an average transaction value above KES 1,000?
SELECT 
    product,
    COUNT(txn_id) AS txn_count,
    ROUND(AVG(amount), 2) AS avg_transaction_value,
    SUM(amount) AS total_revenue
FROM transactions
GROUP BY product
HAVING COUNT(txn_id) > 2000 
   AND AVG(amount) > 1000
ORDER BY total_revenue DESC;


-- Question (g): What is the month-over-month (MoM) revenue growth rate, and how does each month classify (Growth, Flat, Decline)?
WITH monthly_revenue AS (
    SELECT 
        SUBSTR(txn_date, 1, 7) AS txn_month,
        SUM(amount) AS revenue
    FROM transactions
    GROUP BY txn_month
),
lagged_revenue AS (
    SELECT 
        txn_month,
        revenue,
        LAG(revenue) OVER (ORDER BY txn_month) AS prev_month_revenue
    FROM monthly_revenue
)
SELECT 
    txn_month,
    revenue,
    prev_month_revenue,
    ROUND((revenue - prev_month_revenue) * 100.0 / prev_month_revenue, 2) AS mom_growth_pct,
    CASE 
        WHEN prev_month_revenue IS NULL THEN 'Baseline'
        WHEN revenue > prev_month_revenue * 1.02 THEN 'Growth'
        WHEN revenue < prev_month_revenue * 0.98 THEN 'Decline'
        ELSE 'Flat'
    END AS monthly_trend
FROM lagged_revenue
ORDER BY txn_month;


-- Question (h): What is the repeat-purchase interval (days between consecutive transactions) per user, and how are transactions categorized by cadence?
WITH user_txn_gaps AS (
    SELECT 
        txn_id,
        user_id,
        txn_date,
        LAG(txn_date) OVER (PARTITION BY user_id ORDER BY txn_date, txn_id) AS prev_txn_date,
        CAST(JULIANDAY(txn_date) - JULIANDAY(LAG(txn_date) OVER (PARTITION BY user_id ORDER BY txn_date, txn_id)) AS INTEGER) AS days_since_prev
    FROM transactions
)
SELECT 
    CASE 
        WHEN days_since_prev IS NULL THEN '1. First Transaction'
        WHEN days_since_prev <= 7 THEN '2. Fast Repeat (0-7 days)'
        WHEN days_since_prev <= 30 THEN '3. Regular Repeat (8-30 days)'
        ELSE '4. Slow Repeat (>30 days)'
    END AS cadence_segment,
    COUNT(txn_id) AS txn_count,
    ROUND(COUNT(txn_id) * 100.0 / SUM(COUNT(txn_id)) OVER (), 2) AS pct_of_txns
FROM user_txn_gaps
GROUP BY cadence_segment
ORDER BY cadence_segment;