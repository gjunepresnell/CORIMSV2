from django.urls import path
from . import views

urlpatterns = [
    path('list-of-grantees/', views.list_of_grantees, name="list-of-grantees"),
    path('list-of-grantees/all/', views.ListOfGranteesAjaxDatatableView.as_view(), name="view-grantees"),
    path('list-of-grantees-report/', views.list_of_grantees_report, name='list_of_grantees_report'),
]