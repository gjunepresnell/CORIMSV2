from django.urls import path
from . import views
from .views import *

urlpatterns = [
  
    path('grantees-records/', views.records, name='grantees-records'),
    path('grantees-records/all/', views.RecordsGranteeAjaxDatatableView.as_view(), name="view-grantees-records"),
    path('grantee-records/<uuid:grantee_uuid>', views.educ_records, name='grantee-records'),
    path('grantee-records/all/<uuid:grantee_uuid>', views.RecordsAjaxDatatableView.as_view(), name="view-grantee-records"),
    path('grantee-records/create/<uuid:grantee_uuid>', views.RecordsCreateView.as_view(), name="create-grantee-records"),
    path('grantee-records/update/<int:pk>/<uuid:grantee_uuid>', views.RecordsUpdateView.as_view(), name="update-grantee-records"),
    path('grantee-records/delete/<int:pk>/<uuid:grantee_uuid>/',  views.RecordsDeleteView.as_view(),  name="delete-grantee-records"),
    path('generate-application/<uuid:unique_id>/', views.generate_pdf_application, name='generate-application'),
    
    path('ajax/get-educyr-levels/', views.ajax_get_educyr_levels, name='ajax_get_educyr_levels'),
    path('ajax/get-semester/', views.ajax_get_semesters, name='ajax_get_semester'),
    path('ajax/educyr-level-info/', views.ajax_get_educyr_level_info, name='ajax_get_educyr_level_info'),





]