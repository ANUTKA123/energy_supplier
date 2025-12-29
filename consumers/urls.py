from django.urls import path
from . import views

app_name = 'consumers'

urlpatterns = [
    path('', views.index, name='index'),
    path('consumers/<int:consumer_id>/', views.consumer_detail, name='consumer_detail'),
    path('contracts/<int:contract_id>/', views.contract_detail, name='contract_detail'),
    path('contracts/<int:contract_id>/consumption/create/', views.consumption_create, name='consumption_create'),
    path('consumptions/<int:consumption_id>/payment/create/', views.payment_create, name='payment_create'),
    path('payments/<int:payment_id>/edit/', views.payment_update, name='payment_update'),
    path('monitoring/', views.monitoring, name='monitoring'),
]

