from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('grantees-tuition/', login_required(views.tuition), name='grantees-tuition'),
    path('grantees-tuition/all/', login_required(views.GranteeAjaxDatatableView.as_view()), name='view-grantees-tuition'),
    path('grantee-tuition/create/', login_required(views.GranteeTuitionCreateView.as_view()), name='create-grantee-tuition'),
    path('grantee-tuition/view/<uuid:grantee_uuid>/', login_required(views.GranteeTuitionReadView.as_view()), name="view-grantee-tuition-data"),
    path('grantee-tuition/view/<int:pk>/<uuid:grantee_uuid>', login_required(views.TuitionReadView.as_view()), name='view-grantee-tuition'),
    path('grantee-tuition/update/<int:pk>/<uuid:grantee_uuid>/', login_required(views.TuitionUpdateView.as_view()), name="update-grantee-tuition"),
    path('grantee-tuition/delete/<int:pk>/<uuid:grantee_uuid>/', login_required(views.TuitionDeleteView.as_view()), name="delete-grantee-tuition"),
]
