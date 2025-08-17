from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from leaves.models import LeaveBalance

User = get_user_model()

class Command(BaseCommand):
    help = 'Initialize leave balances for all existing users'

    def handle(self, *args, **options):
        # Get all users who don't have a leave balance yet
        users_without_balance = User.objects.filter(leave_balance__isnull=True)
        
        if not users_without_balance.exists():
            self.stdout.write(self.style.SUCCESS('All users already have leave balances.'))
            return
        
        self.stdout.write(f'Creating leave balances for {users_without_balance.count()} users...')
        
        # Create leave balances in bulk for better performance
        leave_balances = [
            LeaveBalance(employee=user) for user in users_without_balance
        ]
        LeaveBalance.objects.bulk_create(leave_balances)
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(leave_balances)} leave balances.')
        )
