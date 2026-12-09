# MSME Supply Chain Assistant

Web app to help small businesses (MSMEs) manage inventory, analyse their sales data and find suppliers. It's a React frontend with a FastAPI backend, and uses a local LLM through Ollama to generate business insights from uploaded data.

## Features

- **Login / signup** with JWT auth and bcrypt-hashed passwords
- **Inventory dashboard** - products, stock levels, total inventory value, and alerts when stock goes below the reorder level (low / critical), with one-click reorder
- **Analytics** - upload a CSV or Excel file of sales or inventory data. It gets cleaned and summarised, then sent to a local LLM (Llama 3.1 via Ollama) for insights and recommendations. If Ollama isn't running, it falls back to a basic statistical summary.
- **Supplier recommendations** - suppliers ranked by a weighted score of rating and distance from the business (haversine), filterable by category
- **Purchase orders** - create orders and move them through approve → receive, which updates stock

## Tech stack

| | |
|---|---|
| Frontend | React, React Router, Tailwind CSS, shadcn/ui, Axios |
| Backend | FastAPI, SQLAlchemy (SQLite by default), Pandas |
| Auth | JWT (python-jose), passlib / bcrypt |
| AI | Ollama (llama3.1:8b) |

## Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env        # set JWT_SECRET_KEY to something random
python server.py            # runs on http://localhost:8001
```

API docs are at `http://localhost:8001/docs`.

For the AI insights, install [Ollama](https://ollama.com) and run `ollama pull llama3.1:8b`.

### Frontend

```bash
cd frontend
cp .env.example .env
yarn install
yarn start                  # http://localhost:3000
```

### Demo data

Open `http://localhost:8001/api/seed/sample-data` once to create sample products and suppliers plus a demo account:

- email: `demo@msme.com`
- password: `demo123`

`backend/sample_data/` has example CSV files you can upload on the Analytics page.

## Configuration (`backend/.env`)

| Variable | Default | |
|---|---|---|
| `DB_URL` | `sqlite:///./msme.db` | any SQLAlchemy URL |
| `JWT_SECRET_KEY` | - | **set this** |
| `JWT_ALGORITHM` | `HS256` | |
| `CORS_ORIGINS` | `*` | comma-separated |
| `LLM_HOST` | `http://localhost:11434` | Ollama server |
| `LLM_MODEL` | `llama3.1:8b` | |

## API overview

| Area | Endpoints |
|---|---|
| Auth | `POST /api/auth/signup`, `POST /api/auth/login` |
| Inventory | `GET /api/inventory/stats`, `GET/POST /api/inventory/products`, `PUT/DELETE /api/inventory/products/{id}`, `GET /api/inventory/alerts`, `POST /api/inventory/products/{id}/reorder` |
| Analytics | `POST /api/analytics/upload`, `POST /api/analytics/insights` |
| Suppliers | `GET/POST /api/suppliers`, `GET /api/recommendations?vendor_lat=&vendor_lon=&category=` |
| Purchase orders | `GET/POST /api/purchase_orders`, `PUT /api/purchase_orders/{id}/approve`, `PUT /api/purchase_orders/{id}/receive` |

## Testing

With the backend running:

```bash
python backend_test.py      # set API_BASE_URL to test another server
```

It goes through signup, login, inventory, file upload, insights, suppliers and purchase orders against the live API.
