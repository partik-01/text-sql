
-- 1. List all products
SELECT p.*
FROM products AS p
ORDER BY p."productCode";

-- 2. Get all customers
SELECT c.*
FROM customers AS c
ORDER BY c."customerNumber";

-- 3. Show all orders
SELECT o.*
FROM orders AS o
ORDER BY o."orderNumber";

-- 4. List all employees
SELECT e.*
FROM employees AS e
ORDER BY e."employeeNumber";

-- 5. Get all offices
SELECT o.*
FROM offices AS o
ORDER BY o."officeCode";

-- 6. Show all product lines
SELECT DISTINCT pl."productLine"
FROM productlines AS pl
ORDER BY pl."productLine";

-- 7. List all payments
SELECT p.*
FROM payments AS p
ORDER BY p."customerNumber", p."checkNumber";

-- 8. Get product names and prices
SELECT p."productName", p."buyPrice", p."MSRP"
FROM products AS p
ORDER BY p."productCode";

-- 9. Get customer names and cities
SELECT c."customerName", c."city"
FROM customers AS c
ORDER BY c."customerNumber";

-- 10. List employee first and last names
SELECT e."firstName", e."lastName"
FROM employees AS e
ORDER BY e."employeeNumber";

-- 11. Get all order dates
SELECT o."orderDate"
FROM orders AS o
ORDER BY o."orderDate", o."orderNumber";

-- 12. Show product vendor list
SELECT DISTINCT p."productVendor"
FROM products AS p
ORDER BY p."productVendor";

-- 13. Get all product codes
SELECT p."productCode"
FROM products AS p
ORDER BY p."productCode";

-- 14. List all countries from offices
SELECT DISTINCT o."country"
FROM offices AS o
ORDER BY o."country";

-- 15. Show all order statuses
SELECT DISTINCT o.status
FROM orders AS o
ORDER BY o.status;

-- 16. Get all payment amounts
SELECT p.amount
FROM payments AS p
ORDER BY p."customerNumber", p."checkNumber";

-- 17. List all job titles
SELECT DISTINCT e."jobTitle"
FROM employees AS e
ORDER BY e."jobTitle";

-- 18. Get customer phone numbers
SELECT c.phone
FROM customers AS c
ORDER BY c."customerNumber";

-- 19. Show product MSRP values
SELECT p."MSRP"
FROM products AS p
ORDER BY p."productCode";

-- 20. List order numbers
SELECT o."orderNumber"
FROM orders AS o
ORDER BY o."orderNumber";

-- 21. Get orders with customer names
SELECT o."orderNumber", o."orderDate", c."customerName"
FROM orders AS o
JOIN customers AS c
  ON c."customerNumber" = o."customerNumber"
ORDER BY o."orderNumber";

-- 22. Get employees with office city
SELECT e."employeeNumber", e."firstName", e."lastName", o.city AS "officeCity"
FROM employees AS e
JOIN offices AS o
  ON o."officeCode" = e."officeCode"
ORDER BY e."employeeNumber";

-- 23. Get payments with customer names
SELECT p."customerNumber", p."checkNumber", p."paymentDate", p.amount, c."customerName"
FROM payments AS p
JOIN customers AS c
  ON c."customerNumber" = p."customerNumber"
ORDER BY p."customerNumber", p."checkNumber";

-- 24. Get order details with product names
SELECT od."orderNumber", od."productCode", pr."productName", od."quantityOrdered", od."priceEach"
FROM orderdetails AS od
JOIN products AS pr
  ON pr."productCode" = od."productCode"
ORDER BY od."orderNumber", od."productCode";

-- 25. Get products with product line description
SELECT pr."productCode", pr."productName", pl."textDescription"
FROM products AS pr
JOIN productlines AS pl
  ON pl."productLine" = pr."productLine"
ORDER BY pr."productCode";

-- 26. Get customers with sales rep names
SELECT c."customerNumber", c."customerName", e."firstName", e."lastName"
FROM customers AS c
LEFT JOIN employees AS e
  ON e."employeeNumber" = c."salesRepEmployeeNumber"
ORDER BY c."customerNumber";

-- 27. Get orders with customer city
SELECT o."orderNumber", o."orderDate", c.city
FROM orders AS o
JOIN customers AS c
  ON c."customerNumber" = o."customerNumber"
ORDER BY o."orderNumber";

-- 28. Get employees and their manager
SELECT e."employeeNumber", e."firstName", e."lastName", m."firstName" AS "managerFirstName", m."lastName" AS "managerLastName"
FROM employees AS e
LEFT JOIN employees AS m
  ON m."employeeNumber" = e."reportsTo"
ORDER BY e."employeeNumber";

-- 29. Get orderdetails with product vendor
SELECT od."orderNumber", od."productCode", pr."productVendor"
FROM orderdetails AS od
JOIN products AS pr
  ON pr."productCode" = od."productCode"
ORDER BY od."orderNumber", od."productCode";

-- 30. Get payments with customer country
SELECT p."customerNumber", p."checkNumber", p.amount, c.country
FROM payments AS p
JOIN customers AS c
  ON c."customerNumber" = p."customerNumber"
ORDER BY p."customerNumber", p."checkNumber";

-- 31. Count customers per country
SELECT c.country, COUNT(*) AS customer_count
FROM customers AS c
GROUP BY c.country
ORDER BY c.country;

-- 32. Total payments per customer
SELECT c."customerNumber", c."customerName", SUM(p.amount) AS total_payments
FROM customers AS c
JOIN payments AS p
  ON p."customerNumber" = c."customerNumber"
GROUP BY c."customerNumber", c."customerName"
ORDER BY c."customerNumber";

-- 33. Number of orders per status
SELECT o.status, COUNT(*) AS order_count
FROM orders AS o
GROUP BY o.status
ORDER BY o.status;

-- 34. Products per product line
SELECT p."productLine", COUNT(*) AS product_count
FROM products AS p
GROUP BY p."productLine"
ORDER BY p."productLine";

-- 35. Employees per office
SELECT e."officeCode", COUNT(*) AS employee_count
FROM employees AS e
GROUP BY e."officeCode"
ORDER BY e."officeCode";

-- 36. Total stock per product vendor
SELECT p."productVendor", SUM(p."quantityInStock") AS total_stock
FROM products AS p
GROUP BY p."productVendor"
ORDER BY p."productVendor";

-- 37. Average buy price per product line
SELECT p."productLine", AVG(p."buyPrice") AS avg_buy_price
FROM products AS p
GROUP BY p."productLine"
ORDER BY p."productLine";

-- 38. Orders per customer
SELECT c."customerNumber", c."customerName", COUNT(o."orderNumber") AS order_count
FROM customers AS c
JOIN orders AS o
  ON o."customerNumber" = c."customerNumber"
GROUP BY c."customerNumber", c."customerName"
ORDER BY c."customerNumber";

-- 39. Max MSRP per product line
SELECT p."productLine", MAX(p."MSRP") AS max_msrp
FROM products AS p
GROUP BY p."productLine"
ORDER BY p."productLine";

-- 40. Min buy price per vendor
SELECT p."productVendor", MIN(p."buyPrice") AS min_buy_price
FROM products AS p
GROUP BY p."productVendor"
ORDER BY p."productVendor";

-- 41. Total number of customers
SELECT COUNT(*) AS total_customers
FROM customers AS c;

-- 42. Total number of products
SELECT COUNT(*) AS total_products
FROM products AS p;

-- 43. Total revenue from payments
SELECT SUM(p.amount) AS total_revenue
FROM payments AS p;

-- 44. Average product price
SELECT AVG(p."buyPrice") AS average_product_price
FROM products AS p;

-- 45. Max payment amount
SELECT MAX(p.amount) AS max_payment_amount
FROM payments AS p;

-- 46. Min payment amount
SELECT MIN(p.amount) AS min_payment_amount
FROM payments AS p;

-- 47. Count total orders
SELECT COUNT(*) AS total_orders
FROM orders AS o;

-- 48. Total quantity in stock
SELECT SUM(p."quantityInStock") AS total_quantity_in_stock
FROM products AS p;

-- 49. Average MSRP
SELECT AVG(p."MSRP") AS average_msrp
FROM products AS p;

-- 50. Number of employees
SELECT COUNT(*) AS total_employees
FROM employees AS e;