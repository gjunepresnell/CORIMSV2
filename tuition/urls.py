from django.urls import path
from . import views

urlpatterns = [
    path('grantees-tuition/', views.tuitions, name='grantees-tuition'),
    path('grantees-tuition/all/', views.TuitionGranteeAjaxDatatableView.as_view(), name="view-grantees-tuition"),
    path('grantee-tuition/<uuid:grantee_uuid>/', views.grantee_tuitions, name='grantee-tuition'),
    path('grantee-tuition/all/<uuid:grantee_uuid>/', views.TuitionsAjaxDatatableView.as_view(), name="view-grantee-tuition"),
    path('grantee-tuition/create/<uuid:grantee_uuid>/', views.TuitionCreateView.as_view(), name="create-grantee-tuition"),
    path('grantee-tuition/update/<int:pk>/<uuid:grantee_uuid>/', views.TuitionUpdateView.as_view(), name="update-grantee-tuition"),
    path('grantee-tuition/delete/<int:pk>/<uuid:grantee_uuid>/', views.TuitionDeleteView.as_view(), name="delete-grantee-tuition"),
    path('grantee-tuition/<int:pk>/<uuid:grantee_uuid>/', views.TuitionReadView.as_view(), name="view-grantee-tuition"),
]
