# Finance Dashboard Backend

A Django REST Framework backend for a finance dashboard system with role-based access control, financial record management, and aggregated analytics.

## Features

- **User & Role Management**: REST APIs for creating users, assigning roles, and active/inactive status (admin); session login for all clients
- **Financial Records**: Full CRUD operations for income/expense tracking
- **Role-Based Access Control**: Granular permissions based on user roles
- **Dashboard Analytics**: Summary endpoints for total income, expenses, net balance, category-wise totals, and trends
- **Soft Delete**: Records can be marked as deleted without permanent removal
- **Filtering & Search**: Advanced filtering by date, category, type, and text search
- **Pagination**: Automatic pagination for list endpoints
- **CORS Support**: Ready for frontend integration

## Technology Stack

- **Backend**: Django 6.0.2 with Django REST Framework 3.17.1
- **Database**: SQLite (default) or MySQL/PostgreSQL (configurable)
- **Authentication**: Session-based (extensible to JWT)
- **API Format**: RESTful JSON

## Project Structure

```
finance_dashboard/
├── core/                    # Main application
│   ├── models.py           # Database models
│   ├── serializers.py      # API serializers
│   ├── views.py            # API views and ViewSets
│   ├── permissions.py      # Custom permission classes
│   ├── auth_utils.py       # Profile resolution helpers
│   ├── exceptions.py       # Custom error handler
│   ├── admin.py            # Admin interface
│   └── migrations/         # Database migrations
├── finance_dashboard/      # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
├── docker-compose.yml
└── .env.example
```

## Quick Start

### Prerequisites

- Python 3.9+
- pip (Python package installer)

### Local Setup (SQLite)

1. **Clone and navigate**:
   ```bash
   cd finance_dashboard
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Apply migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Create superuser**:
   ```bash
   python manage.py createsuperuser
   ```

5. **Run development server**:
   ```bash
   python manage.py runserver
   ```

6. **Access**:
   - API: http://127.0.0.1:8000/api/
   - Admin: http://127.0.0.1:8000/admin/
   - API Root: http://127.0.0.1:8000/api/ (browseable API)

### Docker Setup (MySQL)

1. **Start services**:
   ```bash
   docker-compose up --build
   ```

2. **Access**:
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/

## API Reference

### Authentication

- Log in via **session**: browse to `http://127.0.0.1:8000/api-auth/login/` (or Django admin) so the browser holds the session cookie, or use an API client that persists cookies.
- Every user must have a **UserProfile** with a **Role**. Inactive users (`User.is_active` or `UserProfile.is_active`) cannot use the API.

You can still use **Django admin** or **`python manage.py load_sample_data`** for bootstrap users.

### Endpoints

#### Roles
- `GET /api/roles/` - List all roles (Viewer, Analyst, Admin)
- `GET /api/roles/{id}/` - Role detail (read-only)

#### Users
- `GET /api/users/` - List users (**Admin** only)
- `POST /api/users/` - Create user with password and role (**Admin** only). Body: `username`, `password` (min 8 chars), `role` (`viewer` | `analyst` | `admin`), optional `email`, `first_name`, `last_name`
- `GET /api/users/{id}/` - User detail (**Admin** or that user)
- `PATCH /api/users/{id}/` - Update `email`, `first_name`, `last_name`, `is_active` (**Admin** only; `is_active` stays in sync with profile)
- `DELETE /api/users/{id}/` - Remove user (**Admin** only; cannot delete yourself)

#### User Profiles
- `GET /api/profiles/` - List profiles (**Admin** only)
- `GET /api/profiles/{id}/` - Profile detail (**Admin** or owner of that profile)
- `GET /api/profiles/?role__name=admin` - Filter by role name
- `PATCH /api/profiles/{id}/` - Set `role` (role **id**) and/or `is_active` (**Admin** only; syncs Django `User.is_active`)

#### Financial Records
- `GET /api/records/` - List records (role-based filtering)
- `POST /api/records/` - Create new record (Admin only)
- `GET /api/records/{id}/` - Retrieve record
- `PUT/PATCH /api/records/{id}/` - Update record (Admin only)
- `DELETE /api/records/{id}/` - Soft-delete record (Admin only; row kept, `is_deleted=true`)
- `GET /api/records/summary/` - Summary for current user’s visible records

**Filtering**:
- `?type=income` - Filter by type
- `?category=Salary` - Filter by category
- `?date=2024-01-01` - Filter by date
- `?search=description` - Search in category/description
- `?ordering=-amount` - Order by amount descending

#### Dashboard Summary
- `GET /api/dashboard/` - Aggregated dashboard data (all authenticated users)

**Response**:
```json
{
  "role": "admin",
  "total_income": 50000.00,
  "total_expense": 30000.00,
  "net_balance": 20000.00,
  "category_totals": {
    "Salary": 50000.00,
    "Rent": 15000.00
  },
  "recent_activity_count": 15,
  "type_counts": {
    "income": 5,
    "expense": 10
  },
  "monthly_trend": [
    {
      "month": "2024-01-01",
      "total": 20000.00
    }
  ],
  "weekly_trend": [
    {
      "week": "2024-01-01",
      "total": 8000.00
    }
  ]
}
```

`GET /api/records/summary/` returns the same financial metrics for the caller’s visible records, plus serialized `recent_activity` (last five rows) and both `monthly_trend` and `weekly_trend`.

## Role-Based Access Control

### Viewer
- Can view all records (read-only)
- Can access dashboard and record summary endpoints
- Can retrieve **own** user and profile only (not list all users)
- Cannot create, update, or delete records or manage other users

### Analyst
- Can view **own** records only
- Can access dashboard and record summary (scoped to own data)
- Can retrieve **own** user and profile
- Cannot create, update, or delete records or manage users

### Admin
- Can view all records; create, update, and **soft**-delete records
- Can list/create/update/delete users and list/update profiles (role and active flags)
- Cannot delete their own user account via API

## Data Models

### Role
- `name` (viewer, analyst, admin)
- `description`
- `created_at`, `updated_at`

### UserProfile
- `user` (OneToOne to Django User)
- `role` (ForeignKey to Role)
- `is_active`

### FinancialRecord
- `amount` (Decimal, non-negative)
- `type` (income/expense)
- `category` (string)
- `date` (DateField)
- `description` (optional)
- `created_by` (User)
- `is_deleted` (soft delete flag)
- `created_at`, `updated_at`

## Configuration

### Environment Variables (.env)

Create a `.env` file in the project root:

```env
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Database Options

- **SQLite**: `sqlite:///db.sqlite3` (default, no setup required)
- **MySQL**: `mysql://user:password@host/dbname`
- **PostgreSQL**: `postgres://user:password@host/dbname`

## Admin Interface

Access `/admin/` to:
- Manage Roles
- Manage User Profiles
- Manage Financial Records
- Perform bulk soft delete actions

## Testing

```bash
pytest
```

Uses `pytest.ini` (`DJANGO_SETTINGS_MODULE=finance_dashboard.settings`). You can still run `python manage.py test` for Django’s runner where applicable.

## Assignment alignment

This backend matches the finance-dashboard brief: **user + role management** (REST + admin), **financial CRUD** with filters, **aggregated dashboard APIs** (totals, categories, recent activity, monthly and weekly trends), **role-based access control**, **validation and structured errors**, and **SQLite persistence** (MySQL optional via Docker).

## Assumptions & Trade-offs

1. **SQLite default**: Simple local and assessment use; production should prefer PostgreSQL/MySQL.
2. **Session authentication**: Suited to same-origin or cookie-aware frontends; JWT can be added later.
3. **Soft delete**: `DELETE /api/records/{id}/` sets `is_deleted`; listing excludes deleted rows. Django admin supports bulk soft delete.
4. **Role model**: Separate `Role` row per viewer/analyst/admin for clarity and future extension.
5. **UserProfile**: One profile per `User`; API access requires an active profile and matching active flags on `User` and `UserProfile`.
6. **Two summary endpoints**: `/api/records/summary/` (per-record recent list + income/expense split per month) and `/api/dashboard/` (compact counts + combined monthly/weekly totals).
7. **No email verification**: Acceptable for an assessment; users are provisioned by admin or API.
8. **No rate limiting**: Can be added with middleware if needed.
9. **No API versioning**: Can be added via URL or headers when the client base grows.

## Future Enhancements

- JWT authentication for stateless APIs
- Email notifications for record creation
- Export to CSV/PDF
- Advanced analytics (forecasting, budgeting)
- Multi-currency support
- Audit logging
- API documentation with Swagger/OpenAPI
- Unit and integration tests
- CI/CD pipeline

## License

This project is created for assessment purposes.

## Support

For issues or questions, please refer to the assignment documentation.