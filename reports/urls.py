from django.urls import path
from . import views

urlpatterns = [
    path('list-of-grantees/', views.list_of_grantees, name="list-of-grantees"),
    path('list-of-grantees/all/', views.ListOfGranteesAjaxDatatableView.as_view(), name="view-grantees"),
    path('list-of-grantees-report/', views.list_of_grantees_report, name='list_of_grantees_report'),

    path('grantees-summary/', views.grantees_summary, name="grantees-summary"),
    path('grantees-summary/all/', views.GranteesSummaryAjaxDatatableView.as_view(), name="view-grantees-summary"),
    path('grantees-summary-report/', views.grantees_summary_report, name='grantees_summary_report'),

    path('application-summary/', views.application_summary, name="application-summary"),
    path('application-summary/all/', views.ApplicationSummaryAjaxDatatableView.as_view(), name="view-grantees"),
]