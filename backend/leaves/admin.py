from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import LeaveRequest, LeaveBalance, Holiday

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    """Admin interface for LeaveRequest model."""
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'days', 'status', 'created_at')
    list_filter = ('status', 'leave_type', 'created_at', 'start_date')
    search_fields = ('employee__email', 'employee__first_name', 'employee__last_name', 'reason')
    readonly_fields = ('created_at', 'updated_at', 'approved_on')
    fieldsets = (
        (None, {
            'fields': ('employee', 'leave_type', 'status')
        }),
        (_('Dates'), {
            'fields': ('start_date', 'end_date', 'days')
        }),
        (_('Details'), {
            'fields': ('reason', 'rejection_reason')
        }),
        (_('Approval'), {
            'fields': ('approved_by', 'approved_on'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(LeaveBalance)
class LeaveBalanceAdmin(admin.ModelAdmin):
    """Admin interface for LeaveBalance model."""
    list_display = ('employee', 'sick_leaves', 'casual_leaves', 'earned_leaves', 'last_updated')
    search_fields = ('employee__email', 'employee__first_name', 'employee__last_name')
    readonly_fields = ('last_updated',)
    fieldsets = (
        (None, {
            'fields': ('employee',)
        }),
        (_('Leave Balances'), {
            'fields': (
                ('sick_leaves', 'casual_leaves', 'earned_leaves'),
                ('maternity_leaves', 'paternity_leaves', 'comp_off')
            )
        }),
        (_('Timestamps'), {
            'fields': ('last_updated',),
            'classes': ('collapse',)
        }),
    )

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    """Admin interface for Holiday model."""
    list_display = ('name', 'date', 'recurring')
    list_filter = ('recurring', 'date')
    search_fields = ('name', 'description')
    date_hierarchy = 'date'
    fieldsets = (
        (None, {
            'fields': ('name', 'date', 'recurring')
        }),
        (_('Additional Information'), {
            'fields': ('description',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """Filter holidays by year if specified in the URL query string."""
        qs = super().get_queryset(request)
        year = request.GET.get('year')
        if year and year.isdigit():
            return qs.filter(date__year=year)
        return qs
