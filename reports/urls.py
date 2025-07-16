from django.urls import path
from . import views

urlpatterns = [
    # List of Grantees
    path('list-of-grantees/', views.list_of_grantees, name="list-of-grantees"),
    path('list-of-grantees/all/', views.ListOfGranteesAjaxDatatableView.as_view(), name="view-grantees"),
    path('list-of-grantees-report/', views.list_of_grantees_report, name='list_of_grantees_report'),

    # Grantees Summary
    path('grantees-summary/', views.grantees_summary, name="grantees-summary"),
    path('grantees-summary/all/', views.GranteesSummaryAjaxDatatableView.as_view(), name="view-grantees-summary"),
    path('grantees-summary-report/', views.grantees_summary_report, name='grantees_summary_report'),
    path('export-grantees-summary-report/', views.export_grantees_summary_report, name='export-grantees-summary-report'),

    # Application Summary
    path('application-summary/', views.application_summary, name="application-summary"),
    path('application-summary/all/', views.ApplicationSummaryAjaxDatatableView.as_view(), name="view-grantees"),
    path('application-summary-report/', views.application_summary_report, name='application_summary_report'),
    path('export-application-summary-report/', views.export_application_summary_report, name='export-application-summary-report'),

    # Partner Schools
    path('partner-schools/', views.partner_schools, name="partner-schools"),
    path('partner-schools/all/', views.PartnerSchoolsAjaxDatatableView.as_view(), name="partner-schools-all"),
    path('partner-schools-report/', views.partner_schools_report, name='partner-schools-report'),

    # Stipend Summary
    path('stipend-summary/', views.stipend_summary, name="stipend-summary"),
    path('stipend-summary/all/', views.StipendSummaryAjaxDatatableView.as_view(), name="view-stipend-summary"),
    path('stipend-summary-report/', views.stipend_summary_report, name='stipend-summary-report'),
    path('export-stipend-summary-report/', views.export_stipend_summary_report, name='export-stipend-summary-report'),

    # Tuition Summary
    path('tuition-summary/', views.tuition_summary, name="tuition-summary"),
    path('tuition-summary/all/', views.TuitionSummaryAjaxDatatableView.as_view(), name="view-tuition-summary"),
    path('tuition-summary-report/', views.tuition_summary_report, name='tuition-summary-report'),
    path('export-tuition-summary-report/', views.export_tuition_summary_report, name='export-tuition-summary-report'),
]