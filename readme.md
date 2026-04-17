# Laundry Order Management System

---

## 🔹 Setup Instructions

### Prerequisites
- Python 3.8+
- pip

### Steps

```bash
# 1. Unzip and enter the project folder
cd laundry-system

# 2. Install dependency
pip install flask

# 3. Initialize the database
python database.py

# 4. Run the app
python app.py
```

Visit **http://127.0.0.1:5000** in your browser.

> No separate database setup needed — SQLite file (`laundry.db`) is auto-created on first run.

---

## 🔹 Features Implemented

###  Create Order
- Select an existing customer
- Add multiple garments (Shirt, Pants, Saree, Jacket, Bedsheet, Towel, Dress, Kurta)
- Set quantity per garment
- Prices are hardcoded in `app.py` and auto-calculated
- Total bill computed and saved on submission
- Optional estimated delivery date

###  Order Status Management
- Four statuses: **Received → In Progress → Ready → Delivered**
- Update status from the orders table via a dedicated page

###  View Orders
- All orders listed in a table with Order ID, Customer, Items, Price, Status, Delivery Date
- Filter by **status** (dropdown)
- Search by **customer name or phone number**

###  Basic Dashboard
- Total orders count
- Total revenue (₹)
- Order count broken down per status

###  Bonus Features
- Simple HTML/CSS frontend (no heavy framework)
- Persistent SQLite database
- Estimated delivery date field
- Customer management (add, view, delete)
- Delete individual orders from the UI

---

## 🔹 AI Usage Report

### Tools Used
- **Claude (Anthropic)** — used throughout for scaffolding, logic, templates, and debugging

---

### Sample Prompts

> *"Build a Flask app for a dry cleaning store. It should let me add customers, create orders with multiple garments and quantities, update order status (received / in progress / ready / delivered), and show a dashboard with total orders, revenue, and orders per status. Use SQLite."*

> *"Write the SQLite schema for customers and orders tables. Orders should store garment items as JSON since quantities vary per order."*

> *"In Flask, how do I filter orders by status AND search by customer name or phone, when the orders table only stores customer_id?"*

> *"Write an HTML form where I can add multiple garment rows dynamically with garment type, quantity, and auto-calculated subtotal."*

---

### What AI Got Wrong

| Problem | Fix Applied |
|---|---|
| Generated status values like `PROCESSING` but the UI needed `in progress` (with a space) | Aligned all status strings consistently across routes, templates, and DB |
| Used direct dict key access on `status_counts` — crashes when a status has zero orders | Replaced with `.get('status', 0)` defaults everywhere in the template |
| CSS badge class used `order['status']` directly — spaces in `"in progress"` broke the class name | Added `.replace(' ', '-')` in the Jinja2 template |
| Filter query used a SQL subquery for customer search — overly complex | Simplified to a Python list comprehension matching customer IDs in memory |

---

### What I Improved
- Added cascade delete (removing a customer also removes all their orders)
- Added flash messages for all create / update / delete actions
- Kept CSS split per page instead of one large file for readability
- Added a "Clear" link next to the filter form to reset search state

---

## 🔹 Tradeoffs

### What Was Skipped
- **Authentication** — no login/session; any visitor can access all data
- **REST API** — built as server-rendered HTML (form POST) rather than a JSON API
- **Pagination** — all orders/customers load on one page; fine at small scale
- **Input validation** — minimal server-side validation; relies on HTML `required` attributes

### What I'd Improve With More Time
- Add user login with Flask-Login (basic auth or session-based)
- Expose a proper JSON REST API alongside the UI
- Add search by garment type across all orders
- Add pagination for the orders table
- Validate estimated delivery date (must be in the future)
- Deploy to Render or Railway with Gunicorn as the production server
- Write unit tests for billing calculation and route logic

---


### Sample Images

![Homepage](images/Homepage.png)
![Add customer page](images/Add_customer.png)
![Add orders](images/Add_order.png)
![Customer details](images/Customer_details.png)
![Update page](images/Update.png)


---


## 🔹 API Collection / Demo

The app is UI-based (HTML forms), but all routes can also be hit via **Postman** using form-data.

### Base URL
```
http://127.0.0.1:5000
```

### Routes

| Method | URL | Description | Form Fields |
|--------|-----|-------------|-------------|
| `GET` | `/` | Dashboard + all orders + all customers | `?status=received&search=John` |
| `GET` | `/add_customer` | Show add customer form | — |
| `POST` | `/add_customer` | Create a new customer | `name`, `phone`, `email`, `address` |
| `GET` | `/add_order` | Show add order form | — |
| `POST` | `/add_order` | Create a new order | `customer_id`, `garment[]`, `quantity[]`, `estimated_delivery` |
| `GET` | `/update_status/<id>` | Show update status form | — |
| `POST` | `/update_status/<id>` | Update order status | `status` |
| `GET` | `/view_customer/<id>` | View customer + their orders | — |
| `GET` | `/delete_order/<id>` | Delete an order | — |
| `GET` | `/delete_customer/<id>` | Delete customer + all their orders | — |

---

### Postman Quick-Start

**1. Create a customer**
```
POST http://127.0.0.1:5000/add_customer
Content-Type: application/x-www-form-urlencoded

name=Ravi Kumar&phone=9876543210&email=ravi@example.com&address=Guntur
```

**2. Create an order**
```
POST http://127.0.0.1:5000/add_order
Content-Type: application/x-www-form-urlencoded

customer_id=1&garment[]=shirt&quantity[]=2&garment[]=saree&quantity[]=1&estimated_delivery=2026-04-25
```

**3. Update order status**
```
POST http://127.0.0.1:5000/update_status/1
Content-Type: application/x-www-form-urlencoded

status=ready
```

**4. Filter orders by status**
```
GET http://127.0.0.1:5000/?status=received
```

**5. Search orders by customer name**
```
GET http://127.0.0.1:5000/?search=Ravi
```

---

### Garment Price Reference

| Garment | Price (₹) |
|---------|-----------|
| Shirt | 50 |
| Pants | 60 |
| Saree | 120 |
| Jacket | 150 |
| Bedsheet | 100 |
| Towel | 40 |
| Dress | 110 |
| Kurta | 70 |