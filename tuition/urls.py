from django.urls import path
from . import views

from . import views

urlpatterns = [
    path('tuition/', views.tuition, name="tuition"),
    path('tuition/all/', views.TuitionAjaxDatatableView.as_view(), name="view-tuition"),
    path('create/', views.TuitionCreateView.as_view(), name='create-tuition'),
    path('tuition/update/<uuid:unique_id>/', views.TuitionUpdateView.as_view(), name='update-tuition'),
    path('tuition/delete/<uuid:unique_id>/', views.TuitionDeleteView.as_view(), name="delete-tuition"),
    path('tuition/view/<uuid:unique_id>/', views.TuitionDetailView.as_view(), name="view-tuition"),
]
