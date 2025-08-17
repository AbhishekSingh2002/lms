from rest_framework import serializers
from datetime import date
from django.utils import timezone

from users.serializers import UserSerializer
from .models import (
    LeaveRequest, LeaveBalance, Holiday,
    LeaveType, LeaveStatus
)

class LeaveRequestSerializer(serializers.ModelSerializer):
    """Serializer for LeaveRequest model."""
    employee = UserSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )
    leave_type_display = serializers.CharField(
        source='get_leave_type_display',
        read_only=True
    )
    can_approve = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()

    class Meta:
        model = LeaveRequest
        fields = [
            'id', 'employee', 'leave_type', 'leave_type_display',
            'start_date', 'end_date', 'days', 'reason', 'status',
            'status_display', 'approved_by', 'approved_on',
            'rejection_reason', 'created_at', 'updated_at',
            'can_approve', 'can_cancel', 'can_edit'
        ]
        read_only_fields = [
            'id', 'employee', 'approved_by', 'approved_on',
            'status', 'created_at', 'updated_at',
            'can_approve', 'can_cancel', 'can_edit'
        ]

    def get_can_approve(self, obj):
        """Check if the current user can approve this leave request."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return (
            request.user != obj.employee and
            (request.user.is_superuser or request.user.is_hr or
             request.user.has_perm('leaves.can_approve_leave'))
        )

    def get_can_cancel(self, obj):
        """Check if the current user can cancel this leave request."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return (
            (request.user == obj.employee and obj.status in [LeaveStatus.PENDING, LeaveStatus.APPROVED]) or
            request.user.is_superuser or
            request.user.is_hr
        )

    def get_can_edit(self, obj):
        """Check if the current user can edit this leave request."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return (
            request.user == obj.employee and
            obj.status == LeaveStatus.PENDING
        )

    def validate(self, data):
        """Validate the leave request data."""
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Check if start date is before or equal to end date
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be after start date.'
            })
            
        # Check if dates are in the future
        today = date.today()
        if start_date and start_date < today:
            raise serializers.ValidationError({
                'start_date': 'Start date must be today or in the future.'
            })
            
        return data

class LeaveBalanceSerializer(serializers.ModelSerializer):
    """Serializer for LeaveBalance model."""
    employee = UserSerializer(read_only=True)
    
    class Meta:
        model = LeaveBalance
        fields = [
            'employee', 'sick_leaves', 'casual_leaves',
            'earned_leaves', 'maternity_leaves',
            'paternity_leaves', 'comp_off', 'last_updated'
        ]
        read_only_fields = ['employee', 'last_updated']

class HolidaySerializer(serializers.ModelSerializer):
    """Serializer for Holiday model."""
    class Meta:
        model = Holiday
        fields = ['id', 'name', 'date', 'recurring', 'description']
        read_only_fields = ['id']

class LeaveRequestCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new leave request."""
    class Meta:
        model = LeaveRequest
        fields = [
            'leave_type', 'start_date', 'end_date',
            'days', 'reason'
        ]

    def validate(self, data):
        """Validate the leave request data."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("User must be authenticated.")

        # Call parent validation
        data = super().validate(data)
        
        # Check if user has sufficient leave balance
        leave_type = data.get('leave_type')
        days = data.get('days', 0)
        
        if leave_type != 'other':  # 'other' type doesn't require balance check
            try:
                balance = request.user.leave_balance
                current_balance = getattr(balance, f"{leave_type}_leaves", 0)
                if days > current_balance:
                    raise serializers.ValidationError({
                        'days': f'Insufficient {leave_type} leave balance.'
                    })
            except LeaveBalance.DoesNotExist:
                if days > 0:
                    raise serializers.ValidationError({
                        'leave_type': 'No leave balance found for this user.'
                    })
        
        return data

    def create(self, validated_data):
        """Create a new leave request."""
        validated_data['employee'] = self.context['request'].user
        return super().create(validated_data)

class LeaveActionSerializer(serializers.Serializer):
    """Serializer for leave action (approve/reject)."""
    action = serializers.ChoiceField(choices=['approve', 'reject'])
    reason = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        """Validate the action data."""
        if data['action'] == 'reject' and not data.get('reason'):
            raise serializers.ValidationError({
                'reason': 'Reason is required when rejecting a leave request.'
            })
        return data
