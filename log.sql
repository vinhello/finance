-- find shares owned
SELECT
    stock, price,
    SUM(CASE WHEN type = 'buy' THEN shares ELSE - shares END) AS shares_owned,
    SUM(CASE WHEN type = 'buy' THEN total_cost ELSE - total_cost END) AS holding_value
FROM
    transactions
WHERE
    user_id = ? -- Replace ? with the specific user ID you're querying for
GROUP BY
    stock
HAVING
    shares_owned > 0;


-- test of the above
SELECT
    stock,
    SUM(CASE WHEN type = 'buy' THEN shares ELSE - shares END) AS shares_owned,
    SUM(CASE WHEN type = 'buy' THEN total_cost ELSE - total_cost END) AS holding_value
FROM
    transactions
WHERE
    user_id = 4
GROUP BY
    stock
HAVING
    shares_owned > 0;


-- test totally buy and sell shares in transactions, if greater than 0 then user owns at least 1 share
SELECT user_id, stock, SUM(CASE WHEN type = 'buy' THEN shares WHEN type = 'sell' THEN - shares ELSE 0 END) AS total_shares
FROM transactions
WHERE user_id = 5 AND stock = 'AAAA'
GROUP BY user_id, stock
HAVING total_shares > 0;
