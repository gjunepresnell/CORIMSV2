from django.urls import path
from . import views

urlpatterns = [
    path('tuition/', views.tuition, name="tuition"),
    path('tuition/all/', views.TuitionAjaxDatatableView.as_view(), name="view-tuition"),
]