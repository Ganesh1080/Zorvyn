"""
Django management command to load sample data.
Run with: python manage.py load_sample_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Role, UserProfile, FinancialRecord
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Load sample data for the finance dashboard'

    def handle(self, *args, **options):
        self.stdout.write('Creating roles...')
        viewer_role, _ = Role.objects.get_or_create(
            name=Role.RoleType.VIEWER,
            defaults={'description': 'Can only view dashboard data'}
        )
        analyst_role, _ = Role.objects.get_or_create(
            name=Role.RoleType.ANALYST,
            defaults={'description': 'Can view records and access insights'}
        )
        admin_role, _ = Role.objects.get_or_create(
            name=Role.RoleType.ADMIN,
            defaults={'description': 'Can create, update, and manage records and users'}
        )

        self.stdout.write('Creating users...')
        # Admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@finance.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        UserProfile.objects.get_or_create(user=admin_user, role=admin_role)

        # Analyst user
        analyst_user, created = User.objects.get_or_create(
            username='analyst',
            defaults={
                'email': 'analyst@finance.com',
                'first_name': 'Analyst',
                'last_name': 'User',
                'is_staff': False
            }
        )
        if created:
            analyst_user.set_password('analyst123')
            analyst_user.save()
        UserProfile.objects.get_or_create(user=analyst_user, role=analyst_role)

        # Viewer user
        viewer_user, created = User.objects.get_or_create(
            username='viewer',
            defaults={
                'email': 'viewer@finance.com',
                'first_name': 'Viewer',
                'last_name': 'User',
                'is_staff': False
            }
        )
        if created:
            viewer_user.set_password('viewer123')
            viewer_user.save()
        UserProfile.objects.get_or_create(user=viewer_user, role=viewer_role)

        self.stdout.write('Creating financial records...')
        records_data = [
            # Income records
            {'amount': 5000.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Salary', 'days_ago': 1, 'description': 'Monthly salary'},
            {'amount': 1500.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Freelance', 'days_ago': 5, 'description': 'Web development project'},
            {'amount': 800.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Investment', 'days_ago': 10, 'description': 'Stock dividends'},
            {'amount': 2000.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Bonus', 'days_ago': 15, 'description': 'Quarterly bonus'},
            {'amount': 300.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Gift', 'days_ago': 20, 'description': 'Birthday gift'},
            {'amount': 1200.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Rental Income', 'days_ago': 25, 'description': 'Apartment rent'},
            {'amount': 5000.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Salary', 'days_ago': 31, 'description': 'Previous month salary'},
            {'amount': 1000.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Freelance', 'days_ago': 45, 'description': 'Consulting work'},
            {'amount': 600.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Investment', 'days_ago': 60, 'description': 'Mutual fund returns'},
            {'amount': 1500.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Rental Income', 'days_ago': 90, 'description': 'Office space rent'},
            
            # Expense records
            {'amount': 1500.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Rent', 'days_ago': 1, 'description': 'Monthly apartment rent'},
            {'amount': 300.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Food', 'days_ago': 3, 'description': 'Groceries'},
            {'amount': 150.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Transport', 'days_ago': 5, 'description': 'Gas and parking'},
            {'amount': 200.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Utilities', 'days_ago': 7, 'description': 'Electricity and water'},
            {'amount': 100.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Entertainment', 'days_ago': 10, 'description': 'Movies and dining out'},
            {'amount': 250.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Healthcare', 'days_ago': 12, 'description': 'Medical checkup'},
            {'amount': 400.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Shopping', 'days_ago': 15, 'description': 'Clothes and electronics'},
            {'amount': 500.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Education', 'days_ago': 20, 'description': 'Online courses'},
            {'amount': 1500.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Rent', 'days_ago': 31, 'description': 'Previous month rent'},
            {'amount': 350.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Food', 'days_ago': 35, 'description': 'Restaurant bills'},
            {'amount': 180.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Transport', 'days_ago': 40, 'description': 'Uber and metro'},
            {'amount': 220.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Utilities', 'days_ago': 45, 'description': 'Internet and phone'},
            {'amount': 150.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Entertainment', 'days_ago': 50, 'description': 'Concert tickets'},
            {'amount': 300.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Healthcare', 'days_ago': 60, 'description': 'Dental work'},
            {'amount': 200.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Shopping', 'days_ago': 75, 'description': 'Home decor'},
            {'amount': 450.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Education', 'days_ago': 90, 'description': 'Books and materials'},
        ]

        for record_info in records_data:
            FinancialRecord.objects.get_or_create(
                amount=record_info['amount'],
                type=record_info['type'],
                category=record_info['category'],
                date=date.today() - timedelta(days=record_info['days_ago']),
                description=record_info['description'],
                created_by=admin_user
            )

        # Create some records for analyst user too
        analyst_records = [
            {'amount': 3000.00, 'type': FinancialRecord.RecordType.INCOME, 'category': 'Salary', 'days_ago': 1, 'description': 'Monthly salary'},
            {'amount': 800.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Rent', 'days_ago': 1, 'description': 'Monthly rent'},
            {'amount': 200.00, 'type': FinancialRecord.RecordType.EXPENSE, 'category': 'Food', 'days_ago': 5, 'description': 'Groceries'},
        ]

        for record_info in analyst_records:
            FinancialRecord.objects.get_or_create(
                amount=record_info['amount'],
                type=record_info['type'],
                category=record_info['category'],
                date=date.today() - timedelta(days=record_info['days_ago']),
                description=record_info['description'],
                created_by=analyst_user
            )

        self.stdout.write(self.style.SUCCESS('\nSetup complete!'))
        self.stdout.write('\nUsers created:')
        self.stdout.write("  Admin: username='admin', password='admin123'")
        self.stdout.write("  Analyst: username='analyst', password='analyst123'")
        self.stdout.write("  Viewer: username='viewer', password='viewer123'")
        self.stdout.write(f"\nTotal records: {FinancialRecord.objects.count()}")
        self.stdout.write(f"Total users: {User.objects.count()}")
        self.stdout.write(f"Total roles: {Role.objects.count()}")