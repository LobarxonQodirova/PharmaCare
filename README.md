# PharmaCare - Pharmacy Management System

A production-grade pharmacy management system built with Django REST Framework and React. PharmaCare provides comprehensive tools for pharmacy operations including inventory management, prescription processing, drug interaction checking, point-of-sale, supplier management, batch tracking, expiry alerts, customer profiles, and sales analytics.

---

## Table of Contents

1. [Features](#features)
2. [Tech Stack](#tech-stack)
3. [Architecture](#architecture)
4. [Getting Started](#getting-started)
5. [Configuration](#configuration)
6. [API Documentation](#api-documentation)
7. [Project Structure](#project-structure)
8. [Development](#development)
9. [Testing](#testing)
10. [Deployment](#deployment)

---

## Features

### Inventory Management
- Full medicine catalog with categories, dosage forms, and strength tracking
- Real-time stock levels with minimum threshold alerts
- Batch tracking with manufacturing and expiry dates
- Automated expiry alerts via Celery scheduled tasks
- Barcode/SKU-based product lookup

### Prescription Processing
- Digital prescription entry with doctor and patient details
- Multi-item prescriptions with dosage instructions
- Drug interaction checking engine (contraindications, severity levels)
- Dispensing workflow with pharmacist verification
- Prescription history and refill tracking

### Point of Sale (POS)
- Fast product search by name, barcode, or generic name
- Cart management with real-time pricing
- Multiple payment methods (cash, card, insurance)
- Receipt generation and printing support
- Automatic stock deduction on sale

### Customer Management
- Customer profiles with contact and insurance information
- Prescription history per customer
- Allergy and medical condition tracking
- Insurance information and coverage management

### Supplier Management
- Supplier directory with contact details and terms
- Purchase order creation and tracking
- Order status workflow (draft, submitted, received, cancelled)
- Supplier performance tracking

### Reports and Analytics
- Daily, weekly, monthly sales reports
- Inventory valuation reports
- Expiry tracking reports
- Top-selling medicines analytics
- Revenue and profit analytics with chart visualizations

---

## Tech Stack

| Component   | Technology                        |
|-------------|-----------------------------------|
| Backend     | Django 5.x, Django REST Framework |
| Frontend    | React 18, Redux Toolkit           |
| Database    | PostgreSQL 16                     |
| Cache/Queue | Redis 7                           |
| Task Queue  | Celery 5.x with Redis broker      |
| Web Server  | Nginx                             |
| Containers  | Docker, Docker Compose            |
| Charts      | Recharts                          |
| HTTP Client | Axios                             |
| Styling     | CSS (custom)                      |

---

## Architecture

```
                    +-------------+
                    |   Nginx     |
                    |  (Reverse   |
                    |   Proxy)    |
                    +------+------+
                           |
              +------------+------------+
              |                         |
       +------+------+          +------+------+
       | React SPA   |          | Django API  |
       | (Port 3000) |          | (Port 8000) |
       +-------------+          +------+------+
                                       |
                          +------------+------------+
                          |            |            |
                   +------+--+  +-----+---+  +----+----+
                   |PostgreSQL|  |  Redis  |  | Celery  |
                   |  (5432)  |  | (6379)  |  | Worker  |
                   +----------+  +---------+  +---------+
```

---

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Git

### Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/pharmacare.git
   cd pharmacare
   ```

2. **Copy environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env`** with your actual secrets and configuration values.

4. **Build and start all services:**
   ```bash
   docker-compose up --build -d
   ```

5. **Run database migrations:**
   ```bash
   docker-compose exec backend python manage.py migrate
   ```

6. **Create a superuser:**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

7. **Access the application:**
   - Frontend: http://localhost
   - API: http://localhost/api/
   - Admin: http://localhost/admin/

---

## Configuration

All configuration is managed via environment variables. See `.env.example` for all available options.

Key settings:

| Variable              | Description                        | Default           |
|-----------------------|------------------------------------|--------------------|
| `SECRET_KEY`          | Django secret key                  | (generate one)     |
| `DEBUG`               | Enable debug mode                  | `False`            |
| `DATABASE_URL`        | PostgreSQL connection string       | (see .env.example) |
| `REDIS_URL`           | Redis connection string            | `redis://redis:6379/0` |
| `ALLOWED_HOSTS`       | Comma-separated allowed hosts      | `localhost`        |
| `CORS_ALLOWED_ORIGINS`| Comma-separated CORS origins       | `http://localhost` |

---

## API Documentation

### Authentication
All API endpoints require JWT authentication unless stated otherwise.

- `POST /api/auth/login/` - Obtain JWT token pair
- `POST /api/auth/refresh/` - Refresh access token
- `POST /api/auth/register/` - Register new user (admin only)

### Core Endpoints

| Resource       | Endpoint                    | Methods                   |
|----------------|-----------------------------|---------------------------|
| Medicines      | `/api/inventory/medicines/` | GET, POST, PUT, DELETE    |
| Categories     | `/api/inventory/categories/`| GET, POST, PUT, DELETE    |
| Stock          | `/api/inventory/stock/`     | GET, POST, PUT            |
| Batches        | `/api/inventory/batches/`   | GET, POST, PUT            |
| Prescriptions  | `/api/prescriptions/`       | GET, POST, PUT            |
| Dispensing     | `/api/prescriptions/dispense/` | POST                   |
| Sales          | `/api/pos/sales/`           | GET, POST                 |
| Customers      | `/api/customers/`           | GET, POST, PUT, DELETE    |
| Suppliers      | `/api/suppliers/`           | GET, POST, PUT, DELETE    |
| Purchase Orders| `/api/suppliers/orders/`    | GET, POST, PUT            |
| Reports        | `/api/reports/sales/`       | GET                       |
| Expiry Alerts  | `/api/inventory/expiry-alerts/` | GET                   |

---

## Project Structure

```
pharmacare/
├── backend/
│   ├── config/              # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   ├── asgi.py
│   │   └── celery.py
│   ├── apps/
│   │   ├── accounts/        # User management
│   │   ├── inventory/       # Medicine and stock management
│   │   ├── prescriptions/   # Prescription processing
│   │   ├── pos/             # Point of sale
│   │   ├── customers/       # Customer profiles
│   │   ├── suppliers/       # Supplier and purchase orders
│   │   └── reports/         # Analytics and reporting
│   ├── utils/               # Shared utilities
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/             # API client modules
│   │   ├── components/      # React components
│   │   ├── pages/           # Page-level components
│   │   ├── store/           # Redux store
│   │   ├── hooks/           # Custom React hooks
│   │   └── styles/          # Global styles
│   ├── package.json
│   └── Dockerfile
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## Development

### Running Backend Locally (without Docker)

```bash
cd backend
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Running Frontend Locally (without Docker)

```bash
cd frontend
npm install
npm start
```

### Running Celery Worker

```bash
cd backend
celery -A config worker -l info
```

### Running Celery Beat (Scheduler)

```bash
cd backend
celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## Testing

### Backend Tests

```bash
docker-compose exec backend python manage.py test
```

### Frontend Tests

```bash
docker-compose exec frontend npm test
```

---

## Deployment

### Production Checklist

1. Set `DEBUG=False` in `.env`
2. Generate a strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
4. Set up SSL certificates and update Nginx config
5. Configure proper database credentials
6. Set up log aggregation
7. Configure backup strategy for PostgreSQL
8. Set up monitoring and health checks

### SSL/TLS

To enable HTTPS, update `nginx/nginx.conf` to include your SSL certificate paths and uncomment the HTTPS server block.

---

## License

This project is proprietary software. All rights reserved.
