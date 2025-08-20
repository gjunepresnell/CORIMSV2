from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    # Auth
    path('', views.UserLoginView.as_view(), name='default'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.user_logout_view, name='logout'),

    # Dashboard
    path('index/', login_required(views.index), name='index'),

    # Users
    path('users/', login_required(views.users_view), name="users"),
    path('users/all/', login_required(views.UserAjaxDatatableView.as_view()), name="view-users"),
    path('users/create/', login_required(views.create_user), name="create-user"),
    path('users/update/<int:pk>/', login_required(views.update_user), name="update-user"),
    path('users/delete/<int:pk>/', login_required(views.UserDeleteView.as_view()), name="delete-user"),
    path('users/change-password/<int:pk>/', login_required(views.change_password_user), name="change-password-user"),
    path('user-change-password/', login_required(views.user_change_password), name='user-change-password'),
    path('settings/', login_required(views.settings), name="settings"),

    # Ranks
    path('ranks/', login_required(views.ranks_view), name="ranks"),
    path('ranks/all/', login_required(views.RankAjaxDatatableView.as_view()), name="view-ranks"),
    path('ranks/create/', login_required(views.RankCreateView.as_view()), name="create-rank"),
    path('ranks/update/<int:pk>/', login_required(views.RankUpdateView.as_view()), name="update-rank"),
    path('ranks/delete/<int:pk>/', login_required(views.RankDeleteView.as_view()), name="delete-rank"),

    # Offices
    path('offices/', login_required(views.offices_view), name="offices"),
    path('offices/all/', login_required(views.OfficeAjaxDatatableView.as_view()), name="view-offices"),
    path('offices/create/', login_required(views.OfficeCreateView.as_view()), name="create-office"),
    path('offices/update/<int:pk>/', login_required(views.OfficeUpdateView.as_view()), name="update-office"),
    path('offices/delete/<int:pk>/', login_required(views.OfficeDeleteView.as_view()), name="delete-office"),

    # BOS
    path('bos/', login_required(views.bos_view), name="bos"),
    path('bos/all/', login_required(views.BOSAjaxDatatableView.as_view()), name="view-bos"),
    path('bos/create/', login_required(views.BOSCreateView.as_view()), name="create-bos"),
    path('bos/update/<int:pk>/', login_required(views.BOSUpdateView.as_view()), name="update-bos"),
    path('bos/delete/<int:pk>/', login_required(views.BOSDeleteView.as_view()), name="delete-bos"),

    # Roles
    path('roles/', login_required(views.roles_view), name="roles"),
    path('roles/all/', login_required(views.RoleAjaxDatatableView.as_view()), name="view-roles"),
    path('roles/create/', login_required(views.RoleCreateView.as_view()), name="create-role"),
    path('roles/update/<int:pk>/', login_required(views.RoleUpdateView.as_view()), name="update-role"),
    path('roles/delete/<int:pk>/', login_required(views.RoleDeleteView.as_view()), name="delete-role"),

    # Programs
    path('programs/', login_required(views.programs_view), name="programs"),
    path('programs/all/', login_required(views.ProgramAjaxDatatableView.as_view()), name="view-programs"),
    path('programs/create/', login_required(views.ProgramCreateView.as_view()), name="create-program"),
    path('programs/update/<int:pk>/', login_required(views.ProgramUpdateView.as_view()), name="update-program"),
    path('programs/delete/<int:pk>/', login_required(views.ProgramDeleteView.as_view()), name="delete-program"),

    # Military Status
    path('military_status/', login_required(views.military_status_view), name="military_status"),
    path('military_status/all/', login_required(views.MilStatusAjaxDatatableView.as_view()), name="view-military_status"),
    path('military_status/create/', login_required(views.MilStatusCreateView.as_view()), name="create-military_status"),
    path('military_status/update/<int:pk>/', login_required(views.MilStatusUpdateView.as_view()), name="update-military_status"),
    path('military_status/delete/<int:pk>/', login_required(views.MilStatusDeleteView.as_view()), name="delete-military_status"),

    # AFPCAA Classification
    path('afpcaa_class/', login_required(views.afpcaa_class_view), name="afpcaa_class"),
    path('afpcaa_class/all/', login_required(views.AFPCAAClassificationAjaxDatatableView.as_view()), name="view-afpcaa_class_view"),
    path('afpcaa_class/create/', login_required(views.AFPCAAClassificationCreateView.as_view()), name="create-afpcaa_class_view"),
    path('afpcaa_class/update/<int:pk>/', login_required(views.AFPCAAClassificationUpdateView.as_view()), name="update-afpcaa_class_view"),
    path('afpcaa_class/delete/<int:pk>/', login_required(views.AFPCAAClassificationDeleteView.as_view()), name="delete-afpcaa_class_view"),

    # Education Level
    path('educ_level/', login_required(views.educ_level_view), name="educ_level"),
    path('educ_level/all/', login_required(views.EducLevelAjaxDatatableView.as_view()), name="view-educ_level"),
    path('educ_level/create/', login_required(views.EducLevelCreateView.as_view()), name="create-educ_level"),
    path('educ_level/update/<int:pk>/', login_required(views.EducLevelUpdateView.as_view()), name="update-educ_level"),
    path('educ_level/delete/<int:pk>/', login_required(views.EducLevelDeleteView.as_view()), name="delete-educ_level"),

    # Education Grade Level
    path('educ_grade_level/', login_required(views.educ_grade_level_view), name="educ_grade_level"),
    path('educ_grade_level/all/', login_required(views.EducGradeLevelAjaxDatatableView.as_view()), name="view-educ_grade_level"),
    path('educ_grade_level/create/', login_required(views.EducGradeLevelCreateView.as_view()), name="create-educ_grade_level"),
    path('educ_grade_level/update/<int:pk>/', login_required(views.EducGradeLevelUpdateView.as_view()), name="update-educ_grade_level"),
    path('educ_grade_level/delete/<int:pk>/', login_required(views.EducGradeLevelDeleteView.as_view()), name="delete-educ_grade_level"),

    # Application Status
    path('app_status/', login_required(views.app_status_view), name="app_status"),
    path('app_status/all/', login_required(views.AppStatusAjaxDatatableView.as_view()), name="view-app_status"),
    path('app_status/create/', login_required(views.AppStatusCreateView.as_view()), name="create-app_status"),
    path('app_status/update/<int:pk>/', login_required(views.AppStatusUpdateView.as_view()), name="update-app_status"),
    path('app_status/delete/<int:pk>/', login_required(views.AppStatusDeleteView.as_view()), name="delete-app_status"),

    # Grantee Status
    path('grantee_status/', login_required(views.grantee_status_view), name="grantee_status"),
    path('grantee_status/all/', login_required(views.GranteeStatusAjaxDatatableView.as_view()), name="view-grantee_status"),
    path('grantee_status/create/', login_required(views.GranteeStatusCreateView.as_view()), name="create-grantee_status"),
    path('grantee_status/update/<int:pk>/', login_required(views.GranteeStatusUpdateView.as_view()), name="update-grantee_status"),
    path('grantee_status/delete/<int:pk>/', login_required(views.GranteeStatusDeleteView.as_view()), name="delete-grantee_status"),

    # Tuition Status
    path('ts_status/', login_required(views.ts_status_view), name="ts_status"),
    path('ts_status/all/', login_required(views.TSStatusAjaxDatatableView.as_view()), name="view-ts_status"),
    path('ts_status/create/', login_required(views.TSStatusCreateView.as_view()), name="create-ts_status"),
    path('ts_status/update/<int:pk>/', login_required(views.TSStatusUpdateView.as_view()), name="update-ts_status"),
    path('ts_status/delete/<int:pk>/', login_required(views.TSStatusDeleteView.as_view()), name="delete-ts_status"),

    # School List
    path('school_list/', login_required(views.school_list_view), name="school_list"),
    path('school_list/all/', login_required(views.SchoolListAjaxDatatableView.as_view()), name="view-school_list"),
    path('school_list/create/', login_required(views.SchoolListCreateView.as_view()), name="create-school_list"),
    path('school_list/update/<int:pk>/', login_required(views.SchoolListUpdateView.as_view()), name="update-school_list"),
    path('school_list/delete/<int:pk>/', login_required(views.SchoolListDeleteView.as_view()), name="delete-school_list"),

    # Profile
    path('profile/', login_required(views.profile), name="profile"),
    path('profile/update/<int:pk>/', login_required(views.ProfileUpdateView.as_view()), name="update-profile"),
]


