from django.urls import path
from . import views
from .views import *

urlpatterns = [
    path('application/', views.application, name="application"),
    path('application/all/',views.ApplicationAjaxDatatableView.as_view(), name="view-application"), 
    path('application/create/', views.ApplicationCreateView.as_view(), name='create-application'),
    path('application/view/<uuid:unique_id>/', views.viewApplicationRecord, name='view-application'), 
    
  
    path('application/update/<uuid:unique_id>/', views.ApplicationUpdateView.as_view(), name="update-application"),
    path('application/delete_application/<uuid:unique_id>/', views.ApplicationDeleteView.as_view(), name='delete-application'),


]