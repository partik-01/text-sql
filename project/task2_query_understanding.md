# Task 2: Query Understanding Decomposition

For each question below, the query is broken into structured components before writing SQL.

---

## 1. List all products
-  Intent:  List every product
-  Tables:  products
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 2. Get all customers
-  Intent:  List every customer
-  Tables:  customers
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 3. Show all orders
-  Intent:  List every order
-  Tables:  orders
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 4. List all employees
-  Intent:  List every employee
-  Tables:  employees
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 5. Get all offices
-  Intent:  List every office
-  Tables:  offices
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 6. Show all product lines
-  Intent:  List all product lines
-  Tables:  productlines
-  Columns:  productLine
-  Filters:  None
-  Joins:  None

## 7. List all payments
-  Intent:  List every payment
-  Tables:  payments
-  Columns:  all columns
-  Filters:  None
-  Joins:  None

## 8. Get product names and prices
-  Intent:  Show product names and pricing information
-  Tables:  products
-  Columns:  productName, buyPrice, MSRP
-  Filters:  None
-  Joins:  None

## 9. Get customer names and cities
-  Intent:  Show customer names with their cities
-  Tables:  customers
-  Columns:  customerName, city
-  Filters:  None
-  Joins:  None

## 10. List employee first and last names
-  Intent:  Show employee names
-  Tables:  employees
-  Columns:  firstName, lastName
-  Filters:  None
-  Joins:  None

## 11. Get all order dates
-  Intent:  List all order dates
-  Tables:  orders
-  Columns:  orderDate
-  Filters:  None
-  Joins:  None

## 12. Show product vendor list
-  Intent:  List all unique product vendors
-  Tables:  products
-  Columns:  productVendor
-  Filters:  None
-  Joins:  None

## 13. Get all product codes
-  Intent:  List every product code
-  Tables:  products
-  Columns:  productCode
-  Filters:  None
-  Joins:  None

## 14. List all countries from offices
-  Intent:  List all unique office countries
-  Tables:  offices
-  Columns:  country
-  Filters:  None
-  Joins:  None

## 15. Show all order statuses
-  Intent:  List all unique order statuses
-  Tables:  orders
-  Columns:  status
-  Filters:  None
-  Joins:  None

## 16. Get all payment amounts
-  Intent:  Show every payment amount
-  Tables:  payments
-  Columns:  amount
-  Filters:  None
-  Joins:  None

## 17. List all job titles
-  Intent:  List all unique job titles
-  Tables:  employees
-  Columns:  jobTitle
-  Filters:  None
-  Joins:  None

## 18. Get customer phone numbers
-  Intent:  Show customer phone numbers
-  Tables:  customers
-  Columns:  phone
-  Filters:  None
-  Joins:  None

## 19. Show product MSRP values
-  Intent:  Show product MSRP values
-  Tables:  products
-  Columns:  MSRP
-  Filters:  None
-  Joins:  None

## 20. List order numbers
-  Intent:  List all order numbers
-  Tables:  orders
-  Columns:  orderNumber
-  Filters:  None
-  Joins:  None

## 21. Get orders with customer names
-  Intent:  Show each order with the related customer name
-  Tables:  orders, customers
-  Columns:  orderNumber, orderDate, customerName, customerNumber
-  Filters:  None
-  Joins:  orders.customerNumber = customers.customerNumber

## 22. Get employees with office city
-  Intent:  Show each employee with their office city
-  Tables:  employees, offices
-  Columns:  employeeNumber, firstName, lastName, officeCode, city
-  Filters:  None
-  Joins:  employees.officeCode = offices.officeCode

## 23. Get payments with customer names
-  Intent:  Show each payment with the related customer name
-  Tables:  payments, customers
-  Columns:  customerNumber, checkNumber, paymentDate, amount, customerName
-  Filters:  None
-  Joins:  payments.customerNumber = customers.customerNumber

## 24. Get order details with product names
-  Intent:  Show order line items with product names
-  Tables:  orderdetails, products
-  Columns:  orderNumber, productCode, productName, quantityOrdered, priceEach
-  Filters:  None
-  Joins:  orderdetails.productCode = products.productCode

## 25. Get products with product line description
-  Intent:  Show each product with its product line description
-  Tables:  products, productlines
-  Columns:  productCode, productName, textDescription
-  Filters:  None
-  Joins:  products.productLine = productlines.productLine

## 26. Get customers with sales rep names
-  Intent:  Show customers and their assigned sales representative
-  Tables:  customers, employees
-  Columns:  customerNumber, customerName, firstName, lastName, salesRepEmployeeNumber
-  Filters:  None
-  Joins:  customers.salesRepEmployeeNumber = employees.employeeNumber (left join)

## 27. Get orders with customer city
-  Intent:  Show each order with the customer city
-  Tables:  orders, customers
-  Columns:  orderNumber, orderDate, city
-  Filters:  None
-  Joins:  orders.customerNumber = customers.customerNumber

## 28. Get employees and their manager
-  Intent:  Show each employee with their manager name
-  Tables:  employees (self-join)
-  Columns:  employeeNumber, firstName, lastName, reportsTo, managerFirstName, managerLastName
-  Filters:  None
-  Joins:  employees.reportsTo = employees.employeeNumber

## 29. Get orderdetails with product vendor
-  Intent:  Show order line items with the product vendor
-  Tables:  orderdetails, products
-  Columns:  orderNumber, productCode, productVendor
-  Filters:  None
-  Joins:  orderdetails.productCode = products.productCode

## 30. Get payments with customer country
-  Intent:  Show each payment with the customer country
-  Tables:  payments, customers
-  Columns:  customerNumber, checkNumber, amount, country
-  Filters:  None
-  Joins:  payments.customerNumber = customers.customerNumber

## 31. Count customers per country
-  Intent:  Count customers grouped by country
-  Tables:  customers
-  Columns:  country, customerNumber
-  Filters:  None
-  Joins:  None

## 32. Total payments per customer
-  Intent:  Sum payment amounts for each customer
-  Tables:  customers, payments
-  Columns:  customerNumber, customerName, amount
-  Filters:  None
-  Joins:  customers.customerNumber = payments.customerNumber

## 33. Number of orders per status
-  Intent:  Count orders grouped by status
-  Tables:  orders
-  Columns:  status, orderNumber
-  Filters:  None
-  Joins:  None

## 34. Products per product line
-  Intent:  Count products grouped by product line
-  Tables:  products
-  Columns:  productLine, productCode
-  Filters:  None
-  Joins:  None

## 35. Employees per office
-  Intent:  Count employees grouped by office
-  Tables:  employees
-  Columns:  officeCode, employeeNumber
-  Filters:  None
-  Joins:  None

## 36. Total stock per product vendor
-  Intent:  Sum stock grouped by vendor
-  Tables:  products
-  Columns:  productVendor, quantityInStock
-  Filters:  None
-  Joins:  None

## 37. Average buy price per product line
-  Intent:  Compute average buy price for each product line
-  Tables:  products
-  Columns:  productLine, buyPrice
-  Filters:  None
-  Joins:  None

## 38. Orders per customer
-  Intent:  Count orders for each customer
-  Tables:  customers, orders
-  Columns:  customerNumber, customerName, orderNumber
-  Filters:  None
-  Joins:  customers.customerNumber = orders.customerNumber

## 39. Max MSRP per product line
-  Intent:  Find the highest MSRP in each product line
-  Tables:  products
-  Columns:  productLine, MSRP
-  Filters:  None
-  Joins:  None

## 40. Min buy price per vendor
-  Intent:  Find the lowest buy price for each vendor
-  Tables:  products
-  Columns:  productVendor, buyPrice
-  Filters:  None
-  Joins:  None

## 41. Total number of customers
-  Intent:  Count all customers
-  Tables:  customers
-  Columns:  customerNumber
-  Filters:  None
-  Joins:  None

## 42. Total number of products
-  Intent:  Count all products
-  Tables:  products
-  Columns:  productCode
-  Filters:  None
-  Joins:  None

## 43. Total revenue from payments
-  Intent:  Sum all payment amounts
-  Tables:  payments
-  Columns:  amount
-  Filters:  None
-  Joins:  None

## 44. Average product price
-  Intent:  Compute the average product buy price
-  Tables:  products
-  Columns:  buyPrice
-  Filters:  None
-  Joins:  None

## 45. Max payment amount
-  Intent:  Find the highest payment amount
-  Tables:  payments
-  Columns:  amount
-  Filters:  None
-  Joins:  None

## 46. Min payment amount
-  Intent:  Find the lowest payment amount
-  Tables:  payments
-  Columns:  amount
-  Filters:  None
-  Joins:  None

## 47. Count total orders
-  Intent:  Count all orders
-  Tables:  orders
-  Columns:  orderNumber
-  Filters:  None
-  Joins:  None

## 48. Total quantity in stock
-  Intent:  Sum all product quantities in stock
-  Tables:  products
-  Columns:  quantityInStock
-  Filters:  None
-  Joins:  None

## 49. Average MSRP
-  Intent:  Compute the average MSRP across all products
-  Tables:  products
-  Columns:  MSRP
-  Filters:  None
-  Joins:  None

## 50. Number of employees
-  Intent:  Count all employees
-  Tables:  employees
-  Columns:  employeeNumber
-  Filters:  None
-  Joins:  None
