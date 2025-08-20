from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    # List of Grantees
    path('list-of-grantees/', login_required(views.list_of_grantees), name="list-of-grantees"),
    path('list-of-grantees/all/', login_required(views.ListOfGranteesAjaxDatatableView.as_view()), name="view-list-of-grantees"),
    path('list-of-grantees-report/', login_required(views.list_of_grantees_report), name='list-of-grantees-report'),

    # Grantees Summary
    path('grantees-summary/', login_required(views.grantees_summary), name="grantees-summary"),
    path('grantees-summary/all/', login_required(views.GranteesSummaryAjaxDatatableView.as_view()), name="view-grantees-summary"),
    path('grantees-summary-report/', login_required(views.grantees_summary_report), name='grantees-summary-report'),
    path('export-grantees-summary-report/', login_required(views.export_grantees_summary_report), name='export-grantees-summary-report'),

    # Application Summary
    path('application-summary/', login_required(views.application_summary), name="application-summary"),
    path('application-summary/all/', login_required(views.ApplicationSummaryAjaxDatatableView.as_view()), name="view-application-summary"),
    path('application-summary-report/', login_required(views.application_summary_report), name='application-summary-report'),
    path('export-application-summary-report/', login_required(views.export_application_summary_report), name='export-application-summary-report'),

    # Partner Schools
    path('partner-schools/', login_required(views.partner_schools), name="partner-schools"),
    path('partner-schools/all/', login_required(views.PartnerSchoolsAjaxDatatableView.as_view()), name="view-partner-schools"),
    path('partner-schools-report/', login_required(views.partner_schools_report), name='partner-schools-report'),

    # Stipend Summary
    path('stipend-summary/', login_required(views.stipend_summary), name="stipend-summary"),
    path('stipend-summary/all/', login_required(views.StipendSummaryAjaxDatatableView.as_view()), name="view-stipend-summary"),
    path('stipend-summary-report/', login_required(views.stipend_summary_report), name='stipend-summary-report'),
    path('export-stipend-summary-report/', login_required(views.export_stipend_summary_report), name='export-stipend-summary-report'),

    # Tuition Summary
    path('tuition-summary/', login_required(views.tuition_summary), name="tuition-summary"),
    path('tuition-summary/all/', login_required(views.TuitionSummaryAjaxDatatableView.as_view()), name="view-tuition-summary"),
    path('tuition-summary-report/', login_required(views.tuition_summary_report), name='tuition-summary-report'),
    path('export-tuition-summary-report/', login_required(views.export_tuition_summary_report), name='export-tuition-summary-report'),
]