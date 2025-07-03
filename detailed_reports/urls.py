from django.urls import path
from . import views
from .views import *

urlpatterns = [
    path('approvals/', views.approved_forms, name='approvals'),
    path('approvals/all/', views.GranteeAjaxDatatableView.as_view(), name="view-grantees-approvals"),
    #display stipends of grantee
    path('stipends-approvals/<uuid:grantee_uuid>', views.grantee_stipends, name='stipend-approvals'),
    path('stipends-approvals/all/<uuid:grantee_uuid>', views.StipendsApprovalAjaxDatatableView.as_view(), name="approval-grantee-stipends"),
    # Link to Grantee's Stipend to PDF  
    #path('grantee/view/<uuid:unique_id>/', views.granteerecords, name="view-grantee"),
    # Stipend PDF
    path('stipends-approvals-pdf/<int:pk>/<uuid:grantee_uuid>', views.grantee_stipends_pdf, name='stipends-approvals-pdf'),

    # Tuition
    path('tuitions-approvals/<uuid:grantee_uuid>', views.grantee_tuitions, name='tuition-approvals'),
    path('tuitions-approvals/all/<uuid:grantee_uuid>', views.TuitionApprovalAjaxDatatableView.as_view(), name="approval-grantee-tuitions"),
    # path('tuitions-approvals/all/', TuitionApprovalAjaxDatatableView.as_view(), name='tuition-approvals-all'),

    # Tuition PDF
    path('tuitions-approvals-pdf/<uuid:grantee_uuid>', views.grantee_tuitions_pdf, name='tuition-approvals-pdf'),
    path('tuitions-approvals-pdf/<int:pk>/<uuid:grantee_uuid>', grantee_tuitions_pdf, name='tuitions-approvals-pdf'),
    
]