from django.urls import path
from . import views
from .views import ajax_load_provinces, ajax_load_municipalities, ajax_load_barangays

urlpatterns = [
    path('grantee/', views.grantee, name="grantee"),
    path('grantee/all/', views.GranteeAjaxDatatableView.as_view(), name="view-grantee"),
    path('grantee/create/', views.GranteeCreateView.as_view(), name="create-grantee"),
    path('grantee/update/<uuid:unique_id>/', views.GranteeUpdateView.as_view(), name="update-grantee"),
    path('grantee/delete/<uuid:unique_id>/', views.GranteeDeleteView.as_view(), name="delete-grantee"),

    path('afpcaa/', views.afpcaa, name="afpcaa"),
    path('afpcaa/all/', views.AFPCAAAjaxDatatableView.as_view(), name="view-afpcaa"),
    path('afpcaa/create/', views.AFPCAACreateView.as_view(), name="create-afpcaa"),
    path('afpcaa/update/<uuid:unique_id>/', views.AFPCAAUpdateView.as_view(), name="update-afpcaa"),
    path('afpcaa/delete/<str:unique_id>/', views.AFPCAADeleteView.as_view(), name='delete-afpcaa'),
    #path('afpcaa/delete/<uuid:unique_id>/', views.AFPCAADeleteView.as_view(), name="delete-afpcaa"),

    path('guardian/', views.guardian, name="guardian"),
    path('guardian/all/', views.GuardianAjaxDatatableView.as_view(), name="view-guardian"),
    path('guardian/create/', views.GuardianCreateView.as_view(), name="create-guardian"),
    path('guardian/update/<uuid:unique_id>/', views.GuardianUpdateView.as_view(), name="update-guardian"),
    path('guardian/delete/<uuid:unique_id>/', views.GuardianDeleteView.as_view(), name="delete-guardian"),

    path('ajax/load-provinces/', views.ajax_load_provinces, name='ajax_load_provinces'),
    path('ajax/load-municipalities/', views.ajax_load_municipalities, name='ajax_load_municipalities'),
    path('ajax/load-barangays/', views.ajax_load_barangays, name='ajax_load_barangays'),
]