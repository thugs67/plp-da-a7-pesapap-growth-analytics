- Validation: Check for orphan user_ids and transactions occurring before a user's signup_date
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