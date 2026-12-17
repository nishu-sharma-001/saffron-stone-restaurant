# Saffron & Stone — Full-Stack Restaurant Web Application

A full-stack contemporary dining web application built with **FastAPI**, **SQLite (SQLAlchemy)**, and a responsive **HTML5 / Tailwind CSS / JavaScript** frontend. It combines real-world hospitality UX guidelines (*What to Include vs. What NOT to Include*) with persistent backend storage for menu items, table reservations, and curbside takeout orders.

## ✨ Key Features

- **Dynamic Menu Management (`GET /api/menu`):** Category filtering (`All Courses`, `Starters`, `Mains`, `Desserts`, `Drinks`) with dietary badges (`Veg`, `GF`, `Spicy`) loaded from SQLite with automatic client-side fallback.
- **Persistent Table Reservations (`POST /api/reservations`):** Single-step booking form with server-side validation and unique confirmation reference codes (`#SS-XXXXX`).
- **Takeout Cart & Order Processing (`POST /api/orders`):** Interactive slide-out cart drawer with quantity controls, 5% GST calculation, and database-backed order records (`#ORD-XXXXX`).
- **Admin Overview Endpoint (`GET /api/admin/overview`):** Quick snapshot of total counts and recent reservations/orders.
- **Hospitality UX Field Notes (`#ux-guide`):** Dedicated section documenting *What to Include* vs. *What NOT to Include* based on real-world restaurant research.

## 🛠️ Tech Stack

- **Frontend:** HTML5, Tailwind CSS (CDN), Vanilla JavaScript (`fetch` API), Lucide Icons
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Database:** SQLite with SQLAlchemy ORM

## 📁 Folder Structure

```text
saffron-stone-fullstack/
├── backend/
│   ├── main.py            # FastAPI app, SQLAlchemy models, seed data & REST API routes
│   ├── requirements.txt   # Python dependencies
│   └── saffron_stone.db   # Auto-generated SQLite database on first run
├── frontend/
│   └── index.html         # Responsive UI connected to the FastAPI backend
└── README.md
