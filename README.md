# Django JWT Authentication System

A complete, production-ready Django REST API with JWT authentication, user management, and web interface.

## Features

- 🔐 JWT Authentication with access/refresh tokens
- 👤 User registration and login (API + Web UI)
- 📱 User profile management
- 🛡️ Custom permissions and throttling
- 🔒 Password strength validation
- 📧 Email notifications (configurable)
- 🎨 Responsive web interface
- 🐳 Docker support
- 🧪 Comprehensive test suite
- 📊 Request logging and monitoring
- 🔧 Management commands

## Quick Start

### Using Make (Recommended)
```bash
make setup
make run
```

### Manual Setup
1. **Clone and setup environment:**
   ```bash
   git clone <repository-url>
   cd jwt
   cp .env.example .env
   pip install -r requirements.txt
   ```

2. **Database setup:**
   ```bash
   python manage.py migrate
   python manage.py create_test_users
   ```

3. **Run development server:**
   ```bash
   python manage.py runserver
   ```

4. **Access the application:**
   - Web Interface: http://127.0.0.1:8000/
   - API Documentation: http://127.0.0.1:8000/api/
   - Admin Panel: http://127.0.0.1:8000/admin/

## Docker Setup

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or use Make
make docker-run
```

## API Endpoints

### Authentication
- **POST** `/api/auth/register/` - Simple registration
- **POST** `/api/auth/api/register/` - Detailed registration
- **POST** `/api/auth/login/` - Simple login
- **POST** `/api/auth/api/login/` - Detailed login
- **GET** `/api/auth/protected/` - Protected endpoint

### User Management
- **GET** `/api/auth/api/user-info/` - Get current user info
- **GET/PUT** `/api/auth/api/profile/` - Profile management
- **POST** `/api/auth/api/change-password/` - Change password

### ViewSet Endpoints (REST API)
- **GET** `/api/auth/api/v1/users/` - List users
- **GET** `/api/auth/api/v1/users/me/` - Current user info
- **GET** `/api/auth/api/v1/profiles/` - Profile management
- **GET** `/api/auth/api/v1/profiles/completion/` - Profile completion

### Web Interface
- **GET** `/auth/web/login/` - Login page
- **GET** `/auth/web/register/` - Registration page
- **GET** `/auth/web/dashboard/` - User dashboard
- **GET** `/auth/web/profile/edit/` - Profile edit page

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

## Testing

```bash
# Run all tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report

# Using pytest
pytest

# Using Make
make test
```

## Management Commands

```bash
# Create test users
python manage.py create_test_users --count 10

# Collect static files
python manage.py collectstatic
```

## Project Structure

```
jwt/
├── authentication/          # Main authentication app
│   ├── management/         # Custom management commands
│   ├── migrations/         # Database migrations
│   ├── templates/          # HTML templates
│   ├── admin.py           # Admin configuration
│   ├── apps.py            # App configuration
│   ├── factories.py       # Test factories
│   ├── forms.py           # Django forms
│   ├── middleware.py      # Custom middleware
│   ├── models.py          # Database models
│   ├── permissions.py     # Custom permissions
│   ├── serializers.py     # DRF serializers
│   ├── signals.py         # Django signals
│   ├── tests.py           # Test cases
│   ├── throttles.py       # Rate limiting
│   ├── urls.py            # URL routing
│   ├── utils.py           # Utility functions
│   ├── validators.py      # Custom validators
│   ├── views.py           # Views
│   └── viewsets.py        # DRF ViewSets
├── jwt_auth/               # Django project settings
├── static/                 # Static files
├── media/                  # Media files
├── logs/                   # Log files
├── templates/              # Global templates
├── docker-compose.yml      # Docker configuration
├── Dockerfile             # Docker image
├── Makefile               # Development commands
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Security Features

- JWT token authentication with refresh tokens
- Password strength validation
- Rate limiting on sensitive endpoints
- CORS protection
- Security headers middleware
- Request logging
- Custom permissions

## Development

### Code Quality
```bash
# Format code
black .

# Lint code
flake8 .

# Run pre-commit hooks
pre-commit run --all-files
```

### Available Make Commands
```bash
make help          # Show available commands
make install       # Install dependencies
make migrate       # Run migrations
make test          # Run tests
make run           # Start development server
make clean         # Clean up files
make docker-build  # Build Docker image
make docker-run    # Run with Docker
make setup         # Complete project setup
```

## Production Deployment

1. Set `DEBUG=False` in environment
2. Configure proper database (PostgreSQL recommended)
3. Set up email backend for notifications
4. Configure static file serving
5. Set up SSL/HTTPS
6. Configure logging

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please use the GitHub issue tracker.