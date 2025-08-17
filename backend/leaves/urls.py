from django.urls import path

from . import views

app_name = 'leaves'

urlpatterns = [
    # Leave requests
    path('requests/', views.LeaveRequestListView.as_view(), name='leave-request-list'),
    path('requests/<int:id>/', views.LeaveRequestDetailView.as_view(), name='leave-request-detail'),
    path('requests/<int:id>/action/', views.LeaveActionView.as_view(), name='leave-request-action'),
    
    # Leave balance
    path('balance/', views.MyLeaveBalanceView.as_view(), name='my-leave-balance'),
    
    # Holidays
    path('holidays/', views.HolidayListView.as_view(), name='holiday-list'),
    
    # Dashboard
    path('dashboard/', views.LeaveDashboardView.as_view(), name='leave-dashboard'),
]
