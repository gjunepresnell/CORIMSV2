from django.urls import path
from django.contrib.auth.decorators import login_required
from . import views

urlpatterns = [
    # Records
    path('grantees-records/', login_required(views.records), name='grantees-records'),
    path('grantees-records/all/', login_required(views.RecordsGranteeAjaxDatatableView.as_view()), name="view-grantees-records"),
    path('grantee-records/<uuid:grantee_uuid>', login_required(views.educ_records), name='grantee-records'),
    path('grantee-records/all/<uuid:grantee_uuid>', login_required(views.RecordsAjaxDatatableView.as_view()), name="view-grantee-records"),
    path('grantee-records/create/<uuid:grantee_uuid>', login_required(views.RecordsCreateView.as_view()), name="create-grantee-records"),
    path('grantee-records/update/<int:pk>/<uuid:grantee_uuid>', login_required(views.RecordsUpdateView.as_view()), name="update-grantee-records"),
    path('grantee-records/delete/<int:pk>/<uuid:grantee_uuid>/', login_required(views.RecordsDeleteView.as_view()), name="delete-grantee-records"),

    # PDF generation
    path('generate-application/<uuid:unique_id>/', login_required(views.generate_pdf_application), name='generate-application'),

    # AJAX (also protected — remove login_required here if you need them public)
    path('ajax/get-educyr-levels/', login_required(views.ajax_get_educyr_levels), name='ajax_get_educyr_levels'),
    path('ajax/get-semester/', login_required(views.ajax_get_semesters), name='ajax_get_semester'),
    path('ajax/educyr-level-info/', login_required(views.ajax_get_educyr_level_info), name='ajax_get_educyr_level_info'),
]
