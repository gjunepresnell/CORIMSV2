from django.urls import path
from . import views

urlpatterns = [
    path('tuition/', views.tuition, name="tuition"),
    path('tuition/all/', views.TuitionAjaxDatatableView.as_view(), name="view-tuition"),
    path('tuition/create/', views.TuitionCreateView.as_view(), name='create-tuition'),
    # path('tuition/update/<int:pk>/', views.TuitionUpdateView.as_view(), name="update-tuition"),
    # path('tuition/delete/<int:pk>/', views.TuitionDeleteView.as_view(), name="delete-tuition"),
]