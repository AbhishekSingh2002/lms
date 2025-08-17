from rest_framework import generics, status, permissions, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend

from users.models import User
from .models import (
    LeaveRequest, LeaveBalance, Holiday,
    LeaveStatus, LeaveType
)
from .serializers import (
    LeaveRequestSerializer, LeaveBalanceSerializer,
    HolidaySerializer, LeaveRequestCreateSerializer,
    LeaveActionSerializer
)

class LeaveRequestListView(generics.ListCreateAPIView):
    """View for listing and creating leave requests."""
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['leave_type', 'status', 'employee']
    search_fields = ['employee__email', 'employee__first_name', 'employee__last_name', 'reason']
    ordering_fields = ['start_date', 'end_date', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        queryset = LeaveRequest.objects.all()
        
        # Regular users can only see their own leave requests
        if not (user.is_staff or user.is_hr or user.has_perm('leaves.can_view_all_leaves')):
            queryset = queryset.filter(employee=user)
        
        return queryset.select_related('employee', 'approved_by')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return LeaveRequestCreateSerializer
        return LeaveRequestSerializer

    def perform_create(self, serializer):
        serializer.save(employee=self.request.user)

class LeaveRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View for retrieving, updating, or deleting a leave request."""
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        queryset = LeaveRequest.objects.all()
        
        # Regular users can only see their own leave requests
        if not (user.is_staff or user.is_hr or user.has_perm('leaves.can_view_all_leaves')):
            queryset = queryset.filter(employee=user)
        
        return queryset.select_related('employee', 'approved_by')

    def perform_update(self, serializer):
        instance = self.get_object()
        
        # Only allow updates if the request is still pending
        if instance.status != LeaveStatus.PENDING:
            raise ValidationError({
                'detail': 'Cannot update a leave request that is not pending.'
            })
        
        # Only the owner can update their own leave request
        if instance.employee != self.request.user:
            raise PermissionDenied("You can only update your own leave requests.")
        
        serializer.save()

    def perform_destroy(self, instance):
        # Only allow deletion if the request is still pending
        if instance.status != LeaveStatus.PENDING:
            raise ValidationError({
                'detail': 'Cannot delete a leave request that is not pending.'
            })
        
        # Only the owner can delete their own leave request
        if instance.employee != self.request.user:
            raise PermissionDenied("You can only delete your own leave requests.")
        
        instance.delete()

class LeaveActionView(APIView):
    """View for approving or rejecting leave requests."""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, id, *args, **kwargs):
        try:
            leave_request = LeaveRequest.objects.get(id=id)
        except LeaveRequest.DoesNotExist:
            return Response(
                {"detail": "Leave request not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check permissions
        if not (request.user.is_staff or request.user.is_hr or 
                request.user.has_perm('leaves.can_approve_leave')):
            return Response(
                {"detail": "You do not have permission to perform this action."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if the user is trying to act on their own leave request
        if leave_request.employee == request.user:
            return Response(
                {"detail": "You cannot approve or reject your own leave request."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if the leave request is still pending
        if leave_request.status != LeaveStatus.PENDING:
            return Response(
                {"detail": f"This leave request has already been {leave_request.status}."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = LeaveActionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        action = serializer.validated_data['action']
        
        if action == 'approve':
            # Update leave balance if it's not an 'other' type leave
            if leave_request.leave_type != 'other':
                balance, _ = LeaveBalance.objects.get_or_create(employee=leave_request.employee)
                balance.update_balance(
                    leave_request.leave_type,
                    leave_request.days,
                    increment=False
                )
            
            leave_request.status = LeaveStatus.APPROVED
            leave_request.approved_by = request.user
            leave_request.approved_on = timezone.now()
            leave_request.save()
            
            # TODO: Send approval notification to employee
            
            return Response(
                {"detail": "Leave request approved successfully."},
                status=status.HTTP_200_OK
            )
        
        else:  # reject
            leave_request.status = LeaveStatus.REJECTED
            leave_request.rejection_reason = serializer.validated_data.get('reason', '')
            leave_request.approved_by = request.user
            leave_request.approved_on = timezone.now()
            leave_request.save()
            
            # TODO: Send rejection notification to employee
            
            return Response(
                {"detail": "Leave request rejected successfully."},
                status=status.HTTP_200_OK
            )

class MyLeaveBalanceView(generics.RetrieveAPIView):
    """View for retrieving the current user's leave balance."""
    serializer_class = LeaveBalanceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        balance, _ = LeaveBalance.objects.get_or_create(employee=self.request.user)
        return balance

class HolidayListView(generics.ListAPIView):
    """View for listing holidays."""
    serializer_class = HolidaySerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Holiday.objects.all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['date']
    ordering = ['date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by year if provided
        year = self.request.query_params.get('year')
        if year:
            queryset = queryset.filter(date__year=year)
        
        # Filter by date range if provided
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date and end_date:
            queryset = queryset.filter(date__range=[start_date, end_date])
        
        return queryset

class LeaveDashboardView(APIView):
    """View for leave dashboard data."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now().date()
        
        # Get leave balance
        balance, _ = LeaveBalance.objects.get_or_create(employee=user)
        balance_data = LeaveBalanceSerializer(balance).data
        
        # Get upcoming leaves
        upcoming_leaves = LeaveRequest.objects.filter(
            employee=user,
            status=LeaveStatus.APPROVED,
            start_date__gte=today
        ).order_by('start_date')[:5]
        
        # Get pending requests
        pending_requests = LeaveRequest.objects.filter(
            employee=user,
            status=LeaveStatus.PENDING
        ).order_by('-created_at')
        
        # Get recent activity
        recent_activity = LeaveRequest.objects.filter(
            employee=user
        ).exclude(status=LeaveStatus.PENDING).order_by('-updated_at')[:5]
        
        # Get team leaves (for managers/HR)
        team_leaves = None
        if user.is_hr or user.has_perm('leaves.can_view_all_leaves'):
            team_leaves = LeaveRequest.objects.filter(
                status=LeaveStatus.APPROVED,
                start_date__lte=today + timezone.timedelta(days=30),
                end_date__gte=today
            ).select_related('employee').order_by('start_date')
        
        return Response({
            'balance': balance_data,
            'upcoming_leaves': LeaveRequestSerializer(upcoming_leaves, many=True).data,
            'pending_requests': LeaveRequestSerializer(pending_requests, many=True).data,
            'recent_activity': LeaveRequestSerializer(recent_activity, many=True).data,
            'team_leaves': LeaveRequestSerializer(team_leaves, many=True).data if team_leaves else None,
        })
