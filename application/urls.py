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


    path('grantees-records/', views.records, name='grantees-records'),
    path('grantees-records/all/', views.RecordsGranteeAjaxDatatableView.as_view(), name="view-grantees-records"),
    path('grantee-records/<uuid:grantee_uuid>', views.educ_records, name='grantee-records'),
    path('grantee-records/all/<uuid:grantee_uuid>', views.RecordsAjaxDatatableView.as_view(), name="view-grantee-records"),
    path('grantee-records/create/<uuid:grantee_uuid>', views.RecordsCreateView.as_view(), name="create-grantee-records"),
    path('grantee-records/update/<int:pk>/<uuid:grantee_uuid>', views.RecordsUpdateView.as_view(), name="update-grantee-records"),
    path('grantee-records/delete/<int:pk>/<uuid:grantee_uuid>', views.RecordsDeleteView.as_view(), name="delete-grantee-records"),

  
    path('generate-application/<uuid:unique_id>/', views.generate_pdf_application, name='generate-application'),



]