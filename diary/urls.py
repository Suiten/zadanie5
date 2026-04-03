from django.urls import path
from .views import (
    SignUpView, LoginView, LogoutView,
    TravelListView, UserTravelListView, TravelDetailView,
    TravelCreateView, TravelUpdateView, TravelDeleteView
)

urlpatterns = [
    # Authentication
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    # Travel CRUD and listings
    path('', TravelListView.as_view(), name='travel_list'), # All travels (public)
    path('my-travels/', UserTravelListView.as_view(), name='user_travels'), # Logged-in user's travels
    path('travel/new/', TravelCreateView.as_view(), name='travel_create'),
    path('travel/<int:pk>/', TravelDetailView.as_view(), name='travel_detail'),
    path('travel/<int:pk>/edit/', TravelUpdateView.as_view(), name='travel_edit'),
    path('travel/<int:pk>/delete/', TravelDeleteView.as_view(), name='travel_delete'),
] 