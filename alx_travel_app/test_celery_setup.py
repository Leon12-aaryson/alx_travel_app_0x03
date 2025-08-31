#!/usr/bin/env python
"""
Test script to verify Celery setup and email functionality
Run this script to test if Celery is properly configured
"""

import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

def test_celery_connection():
    """Test if Celery can connect to RabbitMQ"""
    try:
        from core.celery import app
        print("✓ Celery app imported successfully")
        
        # Test connection to broker
        i = app.control.inspect()
        stats = i.stats()
        print("✓ Celery can connect to message broker")
        
        return True
    except Exception as e:
        print(f"✗ Celery connection failed: {e}")
        return False

def test_email_task():
    """Test if email task can be created and queued"""
    try:
        from listings.tasks import send_booking_confirmation_email
        
        # Create a test task (won't actually send email without valid booking ID)
        result = send_booking_confirmation_email.delay(999)  # Invalid ID for testing
        print(f"✓ Email task created successfully with ID: {result.id}")
        
        return True
    except Exception as e:
        print(f"✗ Email task creation failed: {e}")
        return False

def test_django_email_settings():
    """Test Django email configuration"""
    try:
        print(f"Email Backend: {settings.EMAIL_BACKEND}")
        print(f"Email Host: {settings.EMAIL_HOST}")
        print(f"Email Port: {settings.EMAIL_PORT}")
        print(f"Default From Email: {settings.DEFAULT_FROM_EMAIL}")
        
        # Test if we can import Django's email functions
        from django.core.mail import send_mail
        print("✓ Django email functions imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Django email configuration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("Testing Celery and Email Setup...")
    print("=" * 50)
    
    tests = [
        ("Celery Connection", test_celery_connection),
        ("Email Task Creation", test_email_task),
        ("Django Email Settings", test_django_email_settings),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nRunning: {test_name}")
        print("-" * 30)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("Test Results Summary:")
    print("=" * 50)
    
    all_passed = True
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Celery and email setup is working correctly.")
        print("\nNext steps:")
        print("1. Start Celery worker: celery -A core worker --loglevel=info")
        print("2. Create a booking through the API to test email sending")
        print("3. Check worker logs for task execution")
    else:
        print("❌ Some tests failed. Please check the configuration and try again.")
        print("\nCommon issues:")
        print("1. RabbitMQ not running - start with: sudo systemctl start rabbitmq-server")
        print("2. Celery not configured - check core/celery.py and core/settings.py")
        print("3. Django not set up - run: python manage.py migrate")

if __name__ == "__main__":
    main()
