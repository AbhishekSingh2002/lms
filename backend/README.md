# Leave Management System (LMS) API

A RESTful API for managing employee leave requests built with FastAPI and SQLAlchemy.

## Features

- Employee management (CRUD operations)
- Leave request submission and management
- Leave approval workflow
- Leave balance tracking
- JWT-based authentication
- Role-based access control (Admin/Employee)

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite (can be easily switched to PostgreSQL/MySQL)
- **Authentication**: JWT (JSON Web Tokens)
- **ORM**: SQLAlchemy
- **Validation**: Pydantic
- **Testing**: Pytest

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lms/backend
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**
   Create a `.env` file in the backend directory with:
   ```
   SECRET_KEY=your-secret-key
   DATABASE_URL=sqlite:///./lms.db
   ```

5. **Run migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the server**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the server is running, you can access:

- **Interactive API docs**: http://localhost:8000/docs
- **Alternative API docs**: http://localhost:8000/redoc

## Testing

Run the test suite with:
```bash
pytest
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/token` - Get access token
- `POST /api/v1/auth/register` - Register a new user

### Employees
- `GET /api/v1/employees` - List all employees
- `POST /api/v1/employees` - Create a new employee
- `GET /api/v1/employees/{id}` - Get employee details
- `PUT /api/v1/employees/{id}` - Update employee
- `DELETE /api/v1/employees/{id}` - Delete employee

### Leaves
- `GET /api/v1/leaves` - List leaves (with filters)
- `POST /api/v1/leaves` - Create a leave request
- `GET /api/v1/leaves/{id}` - Get leave details
- `PUT /api/v1/leaves/{id}/status` - Update leave status (admin only)
- `POST /api/v1/leaves/{id}/cancel` - Cancel a leave request
- `GET /api/v1/leaves/balance` - Get leave balance

## Development

### Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── endpoints/         # API route handlers
│   ├── core/                  # Core configurations
│   ├── crud/                  # Database operations
│   ├── db/                    # Database configurations
│   ├── models/                # SQLAlchemy models
│   └── schemas/               # Pydantic models
├── tests/                     # Test files
├── alembic/                   # Database migrations
├── .env                       # Environment variables
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

### Database Migrations

This project uses Alembic for database migrations. After making changes to models:

1. Generate a new migration:
   ```bash
   alembic revision --autogenerate -m "description of changes"
   ```

2. Apply migrations:
   ```bash
   alembic upgrade head
   ```

## License

MIT
