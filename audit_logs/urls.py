from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('audit_logs/', login_required(views.audit_logs), name="audit_logs"),
    path('crud-events/all/', login_required(views.CRUDEventAjaxDatatableView.as_view()), name="view-crud-events"),
    path('login-events/all/', login_required(views.LoginEventAjaxDatatableView.as_view()), name="view-login-events"),
    path('request-events/all/', login_required(views.RequestEventAjaxDatatableView.as_view()), name="view-request-events"),
]