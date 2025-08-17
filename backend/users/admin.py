from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, UserProfile

class UserAdmin(BaseUserAdmin):
    """Custom admin interface for the User model."""
    list_display = ('email', 'first_name', 'last_name', 'is_staff', 'is_active', 'is_hr')
    list_filter = ('is_staff', 'is_active', 'is_hr')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'phone_number')}),
        (_('Employment'), {'fields': ('department', 'position', 'date_of_joining')}),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_hr', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2'),
        }),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)
    filter_horizontal = ('groups', 'user_permissions',)

class UserProfileAdmin(admin.ModelAdmin):
    """Admin interface for the UserProfile model."""
    list_display = ('user', 'emergency_contact', 'emergency_phone')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'emergency_contact')
    raw_id_fields = ('user',)

# Register models with their respective admin classes
admin.site.register(User, UserAdmin)
admin.site.register(UserProfile, UserProfileAdmin)
