from django.urls import path
from . import views

urlpatterns = [
  path('grantees-stipends', views.stipends, name='grantees-stipends'),
  path('grantees-stipends/all/', views.GranteeAjaxDatatableView.as_view(), name="view-grantees-stipends"),
  path('grantee-stipends/<uuid:grantee_uuid>', views.grantee_stipends, name='grantee-stipends'),
  path('grantee-stipends/all/<uuid:grantee_uuid>', views.StipendsAjaxDatatableView.as_view(), name="view-grantee-stipends"),
  path('grantee-stipends/create/<uuid:grantee_uuid>', views.StipendCreateView.as_view(), name="create-grantee-stipends"),
  path('grantee-stipends/view/<int:pk>/<uuid:grantee_uuid>', views.StipendReadView.as_view(), name="view-grantee-stipend"),
  path('grantee-stipends/update/<int:pk>/<uuid:grantee_uuid>', views.StipendUpdateView.as_view(), name="update-grantee-stipends"),
  path('grantee-stipends/delete/<int:pk>/<uuid:grantee_uuid>', views.StipendDeleteView.as_view(), name="delete-grantee-stipends"),
]
