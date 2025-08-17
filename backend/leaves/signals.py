from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import LeaveBalance, LeaveRequest, LeaveStatus

User = get_user_model()

@receiver(post_save, sender=User)
def create_user_leave_balance(sender, instance, created, **kwargs):
    """
    Create a LeaveBalance record when a new user is created.
    """
    if created:
        LeaveBalance.objects.create(employee=instance)

@receiver(pre_save, sender=LeaveRequest)
def update_leave_balance_on_status_change(sender, instance, **kwargs):
    """
    Update leave balance when a leave request status changes to approved or rejected.
    """
    if instance.id is None:  # New instance
        return
        
    try:
        old_instance = LeaveRequest.objects.get(id=instance.id)
    except LeaveRequest.DoesNotExist:
        return  # New instance
    
    # If status changed to approved
    if instance.status == LeaveStatus.APPROVED and old_instance.status != LeaveStatus.APPROVED:
        if instance.leave_type != 'other':  # Don't update balance for 'other' leave type
            balance, _ = LeaveBalance.objects.get_or_create(employee=instance.employee)
            balance.update_balance(instance.leave_type, instance.days, increment=False)
    
    # If status was approved but is being changed to something else
    elif old_instance.status == LeaveStatus.APPROVED and instance.status != LeaveStatus.APPROVED:
        if old_instance.leave_type != 'other':  # Don't update balance for 'other' leave type
            balance, _ = LeaveBalance.objects.get_or_create(employee=instance.employee)
            balance.update_balance(old_instance.leave_type, old_instance.days, increment=True)

@receiver(pre_save, sender=LeaveRequest)
def set_approved_by(sender, instance, **kwargs):
    """
    Set the approved_by field when a leave request is approved or rejected.
    """
    if instance.id is None:  # New instance
        return
        
    try:
        old_instance = LeaveRequest.objects.get(id=instance.id)
    except LeaveRequest.DoesNotExist:
        return  # New instance
    
    # If status changed to approved or rejected
    if (instance.status in [LeaveStatus.APPROVED, LeaveStatus.REJECTED] and 
            old_instance.status not in [LeaveStatus.APPROVED, LeaveStatus.REJECTED]):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        # This should be set by the view, but just in case
        if not instance.approved_by:
            # Try to get the current user from thread local if available
            try:
                from crum import get_current_user
                user = get_current_user()
                if user and user.is_authenticated:
                    instance.approved_by = user
            except ImportError:
                pass
        
        # Set approved_on timestamp
        instance.approved_on = timezone.now()

@receiver(post_save, sender=LeaveRequest)
def send_status_notification(sender, instance, created, **kwargs):
    """
    Send a notification to the employee when their leave request status changes.
    """
    if created:
        # Send notification for new leave request (to managers/HR)
        pass
    else:
        # Check if status changed
        try:
            old_instance = LeaveRequest.objects.get(id=instance.id)
            if old_instance.status != instance.status:
                # Send notification to employee about status change
                pass
        except LeaveRequest.DoesNotExist:
            pass

# Connect the signals
def ready():
    # This function is called when the app is ready
    # The signals are connected using the @receiver decorator
    pass
