# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.phone_login, name='phone_login'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('complete-registration/', views.complete_registration, name='complete_registration'),
    path('portfolio/edit/', views.portfolio_edit, name='portfolio_edit'),
    path('logout/', views.logout_view, name='logout'),
    path('portfolio/upload-image/', views.upload_portfolio_image, name='upload_portfolio_image'),
    path('portfolio/delete-image/<int:image_id>/', views.delete_portfolio_image, name='delete_portfolio_image'),
]