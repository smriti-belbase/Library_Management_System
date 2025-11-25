# Library Management System

A modern, responsive web application for managing library resources, built with Django and Bootstrap 5.

## Features

- **User Authentication**
  - User registration and login
  - Admin and regular user roles
  - Secure password management

- **Admin Dashboard**
  - Manage books, users, and transactions
  - View statistics and reports
  - Handle book checkouts and returns

- **User Dashboard**
  - Browse and search books
  - View borrowing history
  - Reserve and renew books
  - Track reading progress

- **Responsive Design**
  - Works on desktop, tablet, and mobile
  - Dark/light theme support
  - Intuitive user interface

## Admin Credentials

**Email/Username:** smriti  
**Password:** smriti

## Installation

1. **Clone the repository**
   ```bash
   git clone [repository-url]
   cd library-management-system
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Admin: http://127.0.0.1:8000/admin/
   - User Login: http://127.0.0.1:8000/accounts/login/
   - User Registration: http://127.0.0.1:8000/accounts/signup/

## Project Structure

```
library_system/
├── accounts/               # User authentication and profiles
│   ├── migrations/         # Database migrations
│   ├── templates/          # HTML templates
│   ├── admin.py           # Admin configurations
│   ├── models.py          # Database models
│   ├── urls.py           # URL routing
│   └── views.py          # View functions
├── library_system/        # Project configuration
│   ├── settings.py       # Django settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py          # WSGI configuration
├── static/               # Static files (CSS, JS, images)
│   ├── css/             # Custom CSS
│   ├── js/              # JavaScript files
│   └── images/          # Image assets
└── templates/            # Base templates
```

## Technologies Used

- **Backend:**
  - Django 5.2.8
  - SQLite (default database)

- **Frontend:**
  - Bootstrap 5.3.3
  - Bootstrap Icons 1.10.0
  - JavaScript (ES6+)
  - jQuery 3.6.0

- **Development Tools:**
  - Git
  - pip (Python package manager)

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support, email support@example.com or open an issue in the repository.

---

**Note:** This is a development version. For production deployment, please ensure to:
- Use a production-ready database (PostgreSQL/MySQL)
- Set `DEBUG = False` in settings.py
- Configure proper static files serving
- Set up proper security measures (HTTPS, CSRF protection, etc.)
