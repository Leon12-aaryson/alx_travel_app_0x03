# ALX Travel App - Background Task Management with Celery

A Django-based travel booking application with background task management using Celery and RabbitMQ for email notifications.

## Features

- **Destination Management**: Create, read, update, and delete travel destinations
- **Booking System**: User-friendly booking interface with confirmation emails
- **Payment Integration**: Chapa payment gateway integration
- **Background Tasks**: Asynchronous email notifications using Celery
- **RESTful API**: Comprehensive API endpoints for all functionality
- **User Authentication**: Secure user management and permissions

## Background Task Management

This application uses **Celery** with **RabbitMQ** as the message broker to handle background tasks, specifically:

- **Booking Confirmation Emails**: Sent automatically when a booking is created
- **Payment Confirmation Emails**: Sent when payments are completed
- **Booking Cancellation Emails**: Sent when bookings are cancelled
- **Trip Reminder Emails**: Sent before check-in dates

## Prerequisites

- Python 3.8+
- Django 4.2.7
- RabbitMQ (for message broker)
- Redis (optional, for result backend)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd alx_travel_app_0x03
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Install and start RabbitMQ**
   
   **On Ubuntu/Debian:**
   ```bash
   sudo apt-get install rabbitmq-server
   sudo systemctl start rabbitmq-server
   sudo systemctl enable rabbitmq-server
   ```
   
   **On macOS:**
   ```bash
   brew install rabbitmq
   brew services start rabbitmq
   ```
   
   **On Windows:**
   Download and install from [RabbitMQ official website](https://www.rabbitmq.com/download.html)

6. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

## Configuration

### Celery Configuration

The application is configured to use RabbitMQ as the message broker:

```python
# settings.py
CELERY_BROKER_URL = 'amqp://guest:guest@localhost:5672//'
CELERY_RESULT_BACKEND = 'rpc://'
```

### Email Configuration

Email settings are configured in `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # Development
EMAIL_HOST = 'localhost'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'noreply@alxtravel.com'
```

For production, update these settings to use your SMTP provider.

## Running the Application

1. **Start Django development server**
   ```bash
   python manage.py runserver
   ```

2. **Start Celery worker** (in a new terminal)
   ```bash
   cd alx_travel_app
   celery -A core worker --loglevel=info
   ```

3. **Start Celery beat** (optional, for scheduled tasks)
   ```bash
   cd alx_travel_app
   celery -A core beat --loglevel=info
   ```

## Testing Background Tasks

### 1. Test Email Task

1. Create a new booking through the API
2. Check the Celery worker logs for task execution
3. Verify email is sent (check console output in development)

### 2. Test Task Queue

1. Create multiple bookings rapidly
2. Observe tasks being queued and processed asynchronously
3. Check RabbitMQ management interface (http://localhost:15672)

### 3. Test Task Failure Handling

1. Temporarily break the email configuration
2. Create a booking
3. Observe error handling and logging

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout

### Destinations
- `GET /api/destinations/` - List all destinations
- `POST /api/destinations/` - Create new destination
- `GET /api/destinations/{id}/` - Get destination details
- `PUT /api/destinations/{id}/` - Update destination
- `DELETE /api/destinations/{id}/` - Delete destination

### Bookings
- `GET /api/bookings/` - List user's bookings
- `POST /api/bookings/` - Create new booking (triggers email)
- `GET /api/bookings/{id}/` - Get booking details
- `PUT /api/bookings/{id}/` - Update booking
- `DELETE /api/bookings/{id}/` - Cancel booking

### Payments
- `POST /api/payments/initiate/` - Initiate payment
- `POST /api/payments/verify/` - Verify payment
- `GET /api/payments/{id}/status/` - Get payment status

## Background Task Architecture

```
User creates booking → Django View → Celery Task Queue → Email Service
     ↓                    ↓              ↓              ↓
  Booking saved    Task triggered   RabbitMQ queue   Email sent
```

### Task Flow

1. **Booking Creation**: User submits booking form
2. **Task Trigger**: `perform_create` method triggers email task
3. **Task Queue**: Task is added to RabbitMQ queue
4. **Task Execution**: Celery worker picks up task
5. **Email Sending**: Email is sent asynchronously
6. **Task Completion**: Task status is updated

## Monitoring and Debugging

### Celery Worker Logs
```bash
celery -A core worker --loglevel=debug
```

### RabbitMQ Management
- Access: http://localhost:15672
- Default credentials: guest/guest

### Task Monitoring
```python
# In Django shell
from listings.tasks import send_booking_confirmation_email
result = send_booking_confirmation_email.delay(booking_id)
print(f"Task ID: {result.id}")
print(f"Task Status: {result.status}")
```

## Production Considerations

1. **Message Broker**: Use production-ready RabbitMQ cluster
2. **Result Backend**: Use Redis or database for task results
3. **Worker Processes**: Configure multiple Celery workers
4. **Monitoring**: Implement Celery monitoring with Flower
5. **Error Handling**: Set up proper error reporting and retry logic
6. **Email Service**: Use reliable SMTP provider (SendGrid, AWS SES, etc.)

## Troubleshooting

### Common Issues

1. **RabbitMQ Connection Failed**
   - Ensure RabbitMQ service is running
   - Check connection URL in settings
   - Verify firewall settings

2. **Tasks Not Executing**
   - Check Celery worker is running
   - Verify task imports in views
   - Check Celery configuration

3. **Emails Not Sending**
   - Verify email settings in Django
   - Check Celery worker logs for errors
   - Test email configuration manually

### Debug Commands

```bash
# Check RabbitMQ status
sudo systemctl status rabbitmq-server

# Check Celery worker status
celery -A core inspect active

# Test Celery connection
celery -A core inspect ping
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is part of the ALX Software Engineering program.

## Support

For support and questions, please refer to the ALX community forums or create an issue in this repository.
