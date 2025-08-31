from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from listings.models import Destination, Booking
from listings.tasks import send_booking_confirmation_email
from datetime import date, timedelta
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test Celery email functionality by creating a test booking and triggering email task'

    def add_arguments(self, parser):
        parser.add_argument(
            '--user-id',
            type=int,
            help='User ID to create test booking for (optional)',
        )
        parser.add_argument(
            '--destination-id',
            type=int,
            help='Destination ID to use for test booking (optional)',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.SUCCESS('Testing Celery Email Functionality...')
        )
        
        try:
            # Get or create test user
            if options['user_id']:
                user = User.objects.get(id=options['user_id'])
            else:
                user, created = User.objects.get_or_create(
                    username='testuser',
                    defaults={
                        'email': 'test@example.com',
                        'first_name': 'Test',
                        'last_name': 'User'
                    }
                )
                if created:
                    user.set_password('testpass123')
                    user.save()
                    self.stdout.write(f'Created test user: {user.username}')
                else:
                    self.stdout.write(f'Using existing user: {user.username}')
            
            # Get or create test destination
            if options['destination_id']:
                destination = Destination.objects.get(id=options['destination_id'])
            else:
                destination, created = Destination.objects.get_or_create(
                    name='Test Destination',
                    defaults={
                        'description': 'A test destination for Celery email testing',
                        'price_per_night': 100.00,
                        'location': 'Test City, Test Country',
                        'image': None
                    }
                )
                if created:
                    self.stdout.write(f'Created test destination: {destination.name}')
                else:
                    self.stdout.write(f'Using existing destination: {destination.name}')
            
            # Create test booking
            check_in = date.today() + timedelta(days=7)
            check_out = date.today() + timedelta(days=10)
            
            booking = Booking.objects.create(
                user=user,
                destination=destination,
                check_in_date=check_in,
                check_out_date=check_out,
                number_of_guests=2,
                total_amount=300.00,
                status='pending'
            )
            
            self.stdout.write(
                self.style.SUCCESS(f'Created test booking: {booking.booking_reference}')
            )
            
            # Test email task
            self.stdout.write('Triggering email task...')
            
            # Trigger the email task asynchronously
            result = send_booking_confirmation_email.delay(booking.id)
            
            self.stdout.write(
                self.style.SUCCESS(f'Email task triggered successfully!')
            )
            self.stdout.write(f'Task ID: {result.id}')
            self.stdout.write(f'Task Status: {result.status}')
            
            # Wait a moment and check task status
            import time
            time.sleep(2)
            
            # Check if task completed
            if result.ready():
                if result.successful():
                    self.stdout.write(
                        self.style.SUCCESS('✓ Email task completed successfully!')
                    )
                    self.stdout.write('Check your console output for the email content.')
                else:
                    self.stdout.write(
                        self.style.ERROR('✗ Email task failed!')
                    )
                    self.stdout.write(f'Error: {result.result}')
            else:
                self.stdout.write(
                    self.style.WARNING('⚠ Email task is still running...')
                )
                self.stdout.write('Make sure Celery worker is running to process the task.')
            
            # Cleanup (optional)
            self.stdout.write('\nTest completed!')
            self.stdout.write('To clean up test data, run:')
            self.stdout.write(f'python manage.py shell -c "from listings.models import Booking; Booking.objects.filter(id={booking.id}).delete()"')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Test failed with error: {str(e)}')
            )
            logger.error(f'Celery email test failed: {str(e)}')
            raise
