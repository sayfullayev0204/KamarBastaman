from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.service_list, name='service_list'),
    path('categories/', views.category_list, name='category_list'),
    
    path('service/create/', views.service_create, name='service_create'),
    path('my-services/', views.my_services, name='my_services'),
    path('service/edit/<int:pk>/', views.service_edit, name='service_edit'),
    path('service/delete/<int:pk>/', views.service_delete, name='service_delete'),
    path('service/<int:pk>/', views.service_detail, name='service_detail'),
    
    path('activate-pro/<int:pk>/', views.activate_pro, name='activate_pro'),
    path('payment-receipt/', views.payment_receipt, name='payment_receipt'),

    
    path('ajax/load-subcategories/', views.load_subcategories, name='ajax_load_subcategories'),

    path('chat/', views.chat_list, name='chat_list'),
    path('chat/<str:chat_type>/<str:identifier>/', views.chat_detail, name='chat_detail'),
    
    # API endpointlari
    path('service/api/send-message/<int:service_id>/', views.send_chat_message, name='send_chat_message'),
    path('service/api/get-messages/<int:service_id>/', views.get_chat_messages, name='get_chat_messages'),
]