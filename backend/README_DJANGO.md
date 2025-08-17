# Leave Management System (LMS) - Backend

A Django REST Framework based backend for a Leave Management System. This system allows employees to request leaves, managers to approve/reject them, and HR to manage leave policies.

## Features

- User authentication with JWT
- Role-based access control (Employee, Manager, HR, Admin)
- Leave request management
- Leave balance tracking
- Holiday calendar
- RESTful API endpoints
- Swagger/OpenAPI documentation

## Prerequisites

- Python 3.8+
- PostgreSQL (recommended) or SQLite
- pip (Python package manager)
- virtualenv (recommended)

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd lms/backend
   ```

2. **Set up a virtual environment**
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Copy `.env.example` to `.env`
   - Update the variables in `.env` with your configuration

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Initialize leave balances** (for existing users)
   ```bash
   python manage.py init_leave_balances
   ```

8. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## API Documentation

Once the server is running, you can access the following:

- **API Documentation (Swagger UI)**: http://localhost:8000/api/docs/
- **Admin Interface**: http://localhost:8000/admin/
- **API Root**: http://localhost:8000/api/v1/

## Project Structure

```
backend/
├── config/                 # Project configuration
│   ├── settings/           # Django settings
│   │   ├── base.py         # Base settings
│   │   ├── development.py  # Development settings
│   │   └── production.py   # Production settings
│   ├── asgi.py            # ASGI config
│   ├── urls.py            # Main URL router
│   └── wsgi.py            # WSGI config
├── users/                  # Users app
│   ├── migrations/         # Database migrations
│   ├── admin.py           # Admin interface
│   ├── models.py          # Data models
│   ├── serializers.py     # API serializers
│   ├── urls.py           # URL router
│   └── views.py          # API views
├── leaves/                # Leaves app
│   ├── management/        # Management commands
│   ├── migrations/        # Database migrations
│   ├── admin.py          # Admin interface
│   ├── models.py         # Data models
│   ├── serializers.py    # API serializers
│   ├── urls.py          # URL router
│   └── views.py         # API views
├── .env.example          # Environment variables template
├── manage.py             # Django management script
└── requirements.txt      # Python dependencies
```

## Available API Endpoints

### Authentication
- `POST /api/v1/auth/token/` - Get JWT token
- `POST /api/v1/auth/token/refresh/` - Refresh JWT token
- `POST /api/v1/auth/register/` - Register new user
- `GET /api/v1/auth/profile/` - Get current user profile
- `PUT /api/v1/auth/profile/` - Update current user profile
- `POST /api/v1/auth/change-password/` - Change password

### Leaves
- `GET /api/v1/leaves/requests/` - List leave requests
- `POST /api/v1/leaves/requests/` - Create leave request
- `GET /api/v1/leaves/requests/<id>/` - Get leave request details
- `PUT /api/v1/leaves/requests/<id>/` - Update leave request
- `DELETE /api/v1/leaves/requests/<id>/` - Delete leave request
- `POST /api/v1/leaves/requests/<id>/action/` - Approve/Reject leave request
- `GET /api/v1/leaves/balance/` - Get current user's leave balance
- `GET /api/v1/leaves/holidays/` - List holidays
- `GET /api/v1/leaves/dashboard/` - Get leave dashboard data

## Testing

To run tests:

```bash
python manage.py test
```

## Deployment

For production deployment, make sure to:

1. Set `DJANGO_DEBUG=False` in your environment variables
2. Configure a production database (PostgreSQL recommended)
3. Set up a proper web server (Nginx + Gunicorn/Uvicorn)
4. Configure HTTPS with Let's Encrypt
5. Set up proper logging and monitoring

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
