from django.urls import path
from . import views
from .views import *
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('approvals/', login_required(views.approved_forms), name='approvals'),
    path('approvals/all/', login_required(views.GranteeAjaxDatatableView.as_view()), name="view-grantees-approvals"),
    
    # Display stipends of grantee
    path('stipends-approvals/<uuid:grantee_uuid>', login_required(views.grantee_stipends), name='stipend-approvals'),
    path('stipends-approvals/all/<uuid:grantee_uuid>', login_required(views.StipendsApprovalAjaxDatatableView.as_view()), name="approval-grantee-stipends"),
    
    # Stipend PDF
    path('stipends-approvals-pdf/<int:pk>/<uuid:grantee_uuid>', login_required(views.grantee_stipends_pdf), name='stipends-approvals-pdf'),

    # Tuition
    path('tuitions-approvals/<uuid:grantee_uuid>', login_required(views.grantee_tuitions), name='tuition-approvals'),
    path('tuitions-approvals/all/', login_required(TuitionApprovalAjaxDatatableView.as_view()), name='tuition-approvals-all'),

    # Tuition PDF
    path('tuitions-approvals-pdf/<uuid:grantee_uuid>', login_required(views.grantee_tuitions_pdf), name='tuition-approvals-pdf'),
    path('tuitions-approvals-pdf/<int:pk>/<uuid:grantee_uuid>', login_required(grantee_tuitions_pdf), name='tuitions-approvals-pdf'),
]