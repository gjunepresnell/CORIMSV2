from django.urls import path
from . import views

urlpatterns = [
  path('grantees-stipends', views.stipends, name='grantees-stipends'),
  path('grantees-stipends/all/', views.GranteeAjaxDatatableView.as_view(), name="view-grantees-stipends"),
  path('grantee-stipends/create', views.GranteeStipendCreateView.as_view(), name="create-grantee-stipend"),
  path('grantee-stipends/view/<uuid:grantee_uuid>', views.GranteeStipendsReadView.as_view(), name="view-grantee-stipends-data"),
  path('grantee-stipends/view/<int:pk>/<uuid:grantee_uuid>', views.StipendReadView.as_view(), name="view-grantee-stipend"),
  path('grantee-stipends/update/<int:pk>/<uuid:grantee_uuid>', views.StipendUpdateView.as_view(), name="update-grantee-stipends"),
  path('grantee-stipends/delete/<int:pk>/<uuid:grantee_uuid>', views.StipendDeleteView.as_view(), name="delete-grantee-stipends"),
]
