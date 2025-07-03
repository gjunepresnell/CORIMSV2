from django.urls import path
from . import views

urlpatterns = [
    path('grantees-tuition/', views.tuition, name='grantees-tuition'),
    path('grantees-tuition/all/', views.GranteeAjaxDatatableView.as_view(), name='view-grantees-tuition'),
    path('grantee-tuition/create/', views.GranteeTuitionCreateView.as_view(), name='create-grantee-tuition'),
    path('grantee-tuition/view/<uuid:grantee_uuid>/', views.GranteeTuitionReadView.as_view(), name="view-grantee-tuition-data"),
    path('grantee-tuition/view/<int:pk>/<uuid:grantee_uuid>',views.TuitionReadView.as_view(),name='view-grantee-tuition'),
    path('grantee-tuition/update/<int:pk>/<uuid:grantee_uuid>/', views.TuitionUpdateView.as_view(), name="update-grantee-tuition"),
    path('grantee-tuition/delete/<int:pk>/<uuid:grantee_uuid>/', views.TuitionDeleteView.as_view(), name="delete-grantee-tuition"),
]
