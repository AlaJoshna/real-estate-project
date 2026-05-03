# PropVault — Real Estate Management System
# Technology Stack: Python (Flask), MySQL, HTML, CSS, JavaScript
## DBMS End-Sem Project | Ala Joshna | AP24110010988

### Stack
- **Backend**: Python Flask + SQLite (zero external DB setup needed)
- **Frontend**: Vanilla HTML/CSS/JavaScript (no npm, no build step)
- **Database**: SQLite with full normalization (3NF), FK constraints, 8 tables

---

## How to Run

### Step 1 — Install Flask (if not installed)
```
pip install flask
```

### Step 2 — Start the server
```
cd realestate
python3 app.py
```

### Step 3 — Open in browser
```
http://localhost:5000
```

TThe system uses MySQL database named 'realestate'.
Make sure MySQL server is running before executing the project.

---

## Features
| Module | Operations |
|---|---|
| Properties | Add, Edit, Delete, Filter by status/type |
| Clients | Add, Edit, Delete |
| Agents | Add, Edit, Delete, View performance |
| Transactions | Record sale/rental with payment |
| Inquiries | Log client inquiries |
| Analytics | Charts — by type, status, city, agent |
| Dashboard | Stats, recent activity, quick actions |

## API Endpoints
| Method | URL | Description |
|---|---|---|
| GET | /api/stats | Dashboard statistics |
| GET/POST | /api/properties | List / Add property |
| GET/PUT/DELETE | /api/properties/:id | Get / Update / Delete |
| GET/POST | /api/clients | List / Add client |
| PUT/DELETE | /api/clients/:id | Update / Delete |
| GET/POST | /api/agents | List / Add agent |
| PUT/DELETE | /api/agents/:id | Update / Delete |
| GET/POST | /api/transactions | List / Add transaction |
| GET/POST | /api/inquiries | List / Add inquiry |
| GET | /api/analytics | All analytics data |

## Database Schema (8 tables, 3NF)
property_type → location → agent → client → property → transaction → inquiry → payment
