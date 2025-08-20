from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    path('grantees-stipends', login_required(views.stipends), name='grantees-stipends'),
    path('grantees-stipends/all/', login_required(views.GranteeAjaxDatatableView.as_view()), name="view-grantees-stipends"),
    path('grantee-stipends/create', login_required(views.GranteeStipendCreateView.as_view()), name="create-grantee-stipend"),
    path('grantee-stipends/view/<uuid:grantee_uuid>', login_required(views.GranteeStipendsReadView.as_view()), name="view-grantee-stipends-data"),
    path('grantee-stipends/view/<int:pk>/<uuid:grantee_uuid>', login_required(views.StipendReadView.as_view()), name="view-grantee-stipend"),
    path('grantee-stipends/update/<int:pk>/<uuid:grantee_uuid>', login_required(views.StipendUpdateView.as_view()), name="update-grantee-stipends"),
    path('grantee-stipends/delete/<int:pk>/<uuid:grantee_uuid>', login_required(views.StipendDeleteView.as_view()), name="delete-grantee-stipends"),
]
