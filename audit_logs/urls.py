from django.urls import path
from . import views

urlpatterns = [
    path('audit_logs/', views.audit_logs, name="audit_logs"),
    path('crud-events/all/', views.CRUDEventAjaxDatatableView.as_view(), name="view-crud-events"),
    path('login-events/all/', views.LoginEventAjaxDatatableView.as_view(), name="view-login-events"),
    path('request-events/all/', views.RequestEventAjaxDatatableView.as_view(), name="view-request-events"),
]
