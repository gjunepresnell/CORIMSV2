from django.urls import path
from . import views
from .views import *

urlpatterns = [
    path('application/', views.application, name="application"),
    path('application/all/',views.ApplicationAjaxDatatableView.as_view(), name="application-ajax"), 
    path('application/create/', views.ApplicationCreateView.as_view(), name='create-application'),
    path('application/view/<uuid:unique_id>/', views.viewApplicationRecord, name='view-application'), 
    
    path('ajax/get-educ-year-levels/', views.get_educ_year_levels, name='ajax_get_educ_year_levels'),
    path('application/update/<uuid:unique_id>/', views.ApplicationUpdateView.as_view(), name="update-application"),
    path('application/delete_application/<uuid:unique_id>/', views.ApplicationDeleteView.as_view(), name='delete-application'),
    path('application/<uuid:unique_id>/update-status/', views.update_application_status, name='update_application_status'),
    path('application/<uuid:unique_id>/history/', views.ApplicationHistoryView.as_view(), name='application-history'),
    path('application/<uuid:unique_id>/history/', ApplicationHistoryView.as_view(), name='application-history'),




]