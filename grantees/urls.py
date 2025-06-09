from django.urls import path
from . import views
from .views import load_provinces, load_municipalities, load_barangays

urlpatterns = [
    path('grantee/', views.grantee, name="grantee"),
    path('grantee/all/', views.GranteeAjaxDatatableView.as_view(), name="view-grantee"),
    path('grantee/create/', views.GranteeCreateView.as_view(), name="create-grantee"),
    path('grantee/update/<uuid:unique_id>/', views.GranteeUpdateView.as_view(), name="update-grantee"),
    path('grantee/view/<uuid:unique_id>/', views.granteerecords, name="view-grantee"),
    path('grantee/view/<str:unique_id>/all/', views.ApplicationListAjaxDatatableView.as_view(), name="view-grantee-applications"),
    path('grantee/history/<uuid:unique_id>/', views.granteehistory, name="view-grantee-history"),
    path('grantee/history/<str:unique_id>/all/', views.StatusHistoryListAjaxDatatableView.as_view(), name="view-grantee-status-history"),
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

    path('ajax/load-provinces/', views.load_provinces, name='load_provinces'),
    path('ajax/load-municipalities/', views.load_municipalities, name='load_municipalities'),
    path('ajax/load-barangays/', views.load_barangays, name='load_barangays'),

    path('generate-grantee-profile/<str:unique_id>/', views.generate_pdf_grantee_profile, name='generate-grantee-profile'),
    path('grantee/<uuid:unique_id>/change-status/', views.change_grantee_status, name='change-grantee-status'),
]