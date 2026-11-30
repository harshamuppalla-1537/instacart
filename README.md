*🛒 INSTACART CLONE*

**🚀 LIVE WEBSITE**

**"CLICK HERE TO OPEN MY WEBSITE" (https://instacart-gu3i.onrender.com/)**

*📌 ABOUT THE PROJECT*

An online grocery shopping application built using Python Flask, SQLite, HTML, CSS and JavaScript.

*✨ FEATURES*

- User Registration and Login
- Grocery Products
- Product Categories
- Shopping Cart
- Order Management

*🛠️ TECHNOLOGIES USED*

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

# instacart# FreshCart – Instacart-style Grocery App
Stack: Flask (backend) + SQLite (database) + HTML/CSS/JS (frontend)

## Run
1. Install Python 3.9+
2. cd backend
3. pip install -r requirements.txt
4. python app.py
5. Open http://127.0.0.1:5000

The database (instacart.db) is created and seeded automatically on first run.

## Structure
- backend/app.py      REST API (products, auth, orders)
- backend/schema.sql  Database tables
- frontend/           UI (index.html, style.css, app.js)

## API
GET /api/products?category=&q=   GET /api/categories
POST /api/register   POST /api/login
POST /api/orders (auth)   GET /api/orders (auth)
