# University Management API

A Django REST Framework API for managing university students, courses, and institutions. This project provides a comprehensive backend for university management systems with features like student enrollment, course management, and data export capabilities.

## Features

- **Student Management**: CRUD operations for student records
- **University Management**: Browse and search universities
- **Course Management**: Browse and search courses  
- **User Authentication**: JWT-based authentication system
- **Student Reports**: Generate detailed student reports with comments
- **Statistics**: Get enrollment statistics and insights
- **Data Export**: Excel export functionality using Celery background tasks
- **Admin Interface**: Django admin with custom actions

## Technology Stack

- **Backend**: Django 5.2.4, Django REST Framework
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: PostgreSQL
- **Background Tasks**: Celery with Redis
- **Data Export**: Pandas, OpenPyXL
- **Environment Management**: python-decouple

## API Endpoints

### Authentication
- `POST /api/token/` - Obtain JWT access and refresh tokens
- `POST /api/token/refresh/` - Refresh access token

### Students
- `GET /api/students/` - List all students (user's own)
- `POST /api/students/` - Create a new student
- `GET /api/students/{id}/` - Get student details
- `PUT /api/students/{id}/` - Update student
- `DELETE /api/students/{id}/` - Delete student
- `GET /api/students/{id}/report/` - Get student report
- `POST /api/students/{id}/report/` - Submit student comment
- `GET /api/students/my_statistics/` - Get user's student statistics

### Universities
- `GET /api/universities/` - List all universities
- `GET /api/universities/{id}/` - Get university details
- Query parameters: `?name=search_term`

### Courses
- `GET /api/courses/` - List all courses
- `GET /api/courses/{id}/` - Get course details
- Query parameters: `?title=search_term&code=search_term`

## Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Redis (for Celery)

### 1. Clone the repository
```bash
git clone <repository-url>
cd django_project
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_NAME=myprojectdb
DATABASE_USER=myprojectuser
DATABASE_PASSWORD=your-password-here
DATABASE_HOST=localhost
DATABASE_PORT=5432
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### 5. Database Setup
```bash
# Create PostgreSQL database
createdb myprojectdb

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### 6. Start Redis (for Celery)
```bash
redis-server
```

### 7. Start Celery Worker (in separate terminal)
```bash
celery -A myproject worker -l info
```

### 8. Run Development Server
```bash
python manage.py runserver
```

## Usage Examples

### 1. Get JWT Token
```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

### 2. Create a Student
```bash
curl -X POST http://localhost:8000/api/students/ \
  -H "Authorization: Bearer your_access_token" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe", 
    "university_id": 1,
    "course_ids": [1, 2]
  }'
```

### 3. Get Student Report
```bash
curl -X GET http://localhost:8000/api/students/1/report/ \
  -H "Authorization: Bearer your_access_token"
```

## Project Structure

```
django_project/
├── myproject/              # Django project settings
│   ├── settings.py         # Main settings with environment variables
│   ├── urls.py            # Main URL configuration
│   ├── celery.py          # Celery configuration
│   └── wsgi.py/asgi.py    # WSGI/ASGI configuration
├── university/             # Main Django app
│   ├── models.py          # Database models with relationships
│   ├── serializers.py     # DRF serializers with validation
│   ├── views.py           # API views and business logic
│   ├── urls.py            # App URL patterns
│   ├── admin.py           # Django admin configuration
│   ├── permissions.py     # Custom permissions
│   ├── tasks.py           # Celery background tasks
│   └── migrations/        # Database migrations
├── exports/               # Excel export files
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Development Best Practices Implemented

- ✅ Environment-based configuration
- ✅ Proper model relationships and validation
- ✅ JWT authentication and permissions
- ✅ Database query optimization (select_related, prefetch_related)
- ✅ Transaction management
- ✅ Comprehensive error handling and logging
- ✅ API documentation and examples
- ✅ Background task processing
- ✅ Admin interface customization
- ✅ Clean code with proper comments

## Security Features

- Environment variables for sensitive data
- JWT token authentication
- User-based data isolation
- Input validation and sanitization
- HTTPS-ready security headers
- Protection against common vulnerabilities

## Testing

Run tests with:
```bash
python manage.py test
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is for educational purposes.

## Support

For questions or issues, please create an issue in the repository.
