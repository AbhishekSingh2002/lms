from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator

from users.models import User

class LeaveType(models.TextChoices):
    """Enum for different types of leave."""
    SICK = 'sick', _('Sick Leave')
    CASUAL = 'casual', _('Casual Leave')
    EARNED = 'earned', _('Earned Leave')
    MATERNITY = 'maternity', _('Maternity Leave')
    PATERNITY = 'paternity', _('Paternity Leave')
    COMP_OFF = 'comp_off', _('Compensatory Off')
    LOP = 'lop', _('Loss of Pay')
    OTHER = 'other', _('Other')

class LeaveStatus(models.TextChoices):
    """Enum for leave request statuses."""
    PENDING = 'pending', _('Pending')
    APPROVED = 'approved', _('Approved')
    REJECTED = 'rejected', _('Rejected')
    CANCELLED = 'cancelled', _('Cancelled')

class LeaveRequest(models.Model):
    """Model for employee leave requests."""
    employee = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='leave_requests',
        verbose_name=_('employee')
    )
    leave_type = models.CharField(
        max_length=20,
        choices=LeaveType.choices,
        default=LeaveType.CASUAL,
        verbose_name=_('leave type')
    )
    start_date = models.DateField(verbose_name=_('start date'))
    end_date = models.DateField(verbose_name=_('end date'))
    days = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        validators=[MinValueValidator(0.5), MaxValueValidator(365)],
        verbose_name=_('number of days')
    )
    reason = models.TextField(verbose_name=_('reason for leave'))
    status = models.CharField(
        max_length=20,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING,
        verbose_name=_('status')
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_leaves',
        verbose_name=_('approved by')
    )
    approved_on = models.DateTimeField(null=True, blank=True, verbose_name=_('approved on'))
    rejection_reason = models.TextField(blank=True, null=True, verbose_name=_('rejection reason'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('created at'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('updated at'))

    class Meta:
        verbose_name = _('leave request')
        verbose_name_plural = _('leave requests')
        ordering = ['-created_at']
        permissions = [
            ('can_approve_leave', 'Can approve leave requests'),
            ('can_view_all_leaves', 'Can view all leave requests'),
        ]

    def __str__(self):
        return f"{self.employee.email} - {self.leave_type} ({self.start_date} to {self.end_date})"

    def save(self, *args, **kwargs):
        # Auto-calculate days if not provided
        if not self.days and self.start_date and self.end_date:
            delta = (self.end_date - self.start_date).days + 1
            self.days = delta if delta > 0 else 0.5  # Half-day leave
        super().save(*args, **kwargs)

class LeaveBalance(models.Model):
    """Model to track leave balances for employees."""
    employee = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='leave_balance',
        verbose_name=_('employee')
    )
    sick_leaves = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('sick leaves')
    )
    casual_leaves = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('casual leaves')
    )
    earned_leaves = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('earned leaves')
    )
    maternity_leaves = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('maternity leaves')
    )
    paternity_leaves = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('paternity leaves')
    )
    comp_off = models.DecimalField(
        max_digits=4,
        decimal_places=1,
        default=0,
        verbose_name=_('compensatory off')
    )
    last_updated = models.DateTimeField(auto_now=True, verbose_name=_('last updated'))

    class Meta:
        verbose_name = _('leave balance')
        verbose_name_plural = _('leave balances')

    def __str__(self):
        return f"Leave balance for {self.employee.email}"

    def get_balance(self, leave_type):
        """Get balance for a specific leave type."""
        return getattr(self, f"{leave_type}_leaves", 0)

    def update_balance(self, leave_type, days, increment=True):
        """Update leave balance for a specific leave type."""
        field_name = f"{leave_type}_leaves"
        if hasattr(self, field_name):
            current = getattr(self, field_name)
            if increment:
                setattr(self, field_name, current + days)
            else:
                setattr(self, field_name, max(0, current - days))
            self.save()

class Holiday(models.Model):
    """Model for company holidays."""
    name = models.CharField(max_length=100, verbose_name=_('holiday name'))
    date = models.DateField(verbose_name=_('date'))
    recurring = models.BooleanField(
        default=True,
        help_text=_('Whether this holiday recurs every year'),
        verbose_name=_('recurring')
    )
    description = models.TextField(blank=True, null=True, verbose_name=_('description'))

    class Meta:
        verbose_name = _('holiday')
        verbose_name_plural = _('holidays')
        ordering = ['date']

    def __str__(self):
        return f"{self.name} ({self.date})"
