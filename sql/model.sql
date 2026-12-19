PRAGMA foreign_keys = ON;
CREATE TABLE product (
    sku TEXT PRIMARY KEY NOT NULL,
    category TEXT NOT NULL,
    price INTEGER NOT NULL CHECK(price > 0),
    cost INTEGER NOT NULL CHECK(cost BETWEEN 0 AND price)
);
CREATE TABLE sale (
    ticket INTEGER PRIMARY KEY,
    period TEXT NOT NULL,
    channel TEXT NOT NULL CHECK(channel IN ('Web','Boutique')),
    city TEXT NOT NULL,
    sku TEXT NOT NULL REFERENCES product,
    discount INTEGER NOT NULL CHECK(discount IN (0,10,20)),
    returned INTEGER NOT NULL CHECK(returned IN (0,1))
);
-- All amounts in whole euros. The catalogue uses prices divisible by ten.
CREATE VIEW economics AS
WITH base AS (
    SELECT s.*, category, price * (100-discount)/100 AS paid, cost,
           CASE channel WHEN 'Web' THEN 12 ELSE 4 END AS fulfilment
    FROM sale s JOIN product USING(sku)
)
SELECT *, paid * (1-returned) AS revenue,
       (paid-cost)*(1-returned)-fulfilment-18*returned AS contribution
FROM base;

CREATE VIEW monthly AS
SELECT period, channel, city, category, COUNT(*) AS tickets,
       SUM(returned) AS returns, SUM(paid) AS billed,
       SUM(revenue) AS revenue, SUM(contribution) AS contribution
FROM economics
GROUP BY period, channel, city, category;
