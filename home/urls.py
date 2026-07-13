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

    # Profile
    path('profile/', login_required(views.profile), name="profile"),
    path('profile/update/<int:pk>/', login_required(views.ProfileUpdateView.as_view()), name="update-profile"),

    path('employees/', login_required(views.employees_view), name="employees"),
    path('employees/all/', login_required(views.EmployeeAjaxDatatableView.as_view()), name="view-employees"),
    path('employees/create/', login_required(views.EmployeeCreateView.as_view()), name="create-employee"),
    path('employees/update/<int:pk>/', login_required(views.EmployeeUpdateView.as_view()), name="update-employee"),
    path('employees/delete/<int:pk>/', login_required(views.EmployeeDeleteView.as_view()), name="delete-employee"),
    path('employees/<int:pk>/', login_required(views.employee_view), name="view-employee"),
    path('employees/<int:pk>/deductions/all/', login_required(views.EmployeeDeductionAjaxDatatableView.as_view()), name="view-employee-deductions"),
    path('employees/<int:pk>/deductions/print/', login_required(views.employee_deductions_print_view), name="print-employee-deductions"),

    path('deductions/', login_required(views.deductions_view), name="deductions"),
    path('deductions/all/', login_required(views.DeductionAjaxDatatableView.as_view()), name="view-deductions"),
    path('deductions/create/', login_required(views.DeductionCreateView.as_view()), name="create-deduction"),
    path('deductions/update/<int:pk>/', login_required(views.DeductionUpdateView.as_view()), name="update-deduction"),
    path('deductions/delete/<int:pk>/', login_required(views.DeductionDeleteView.as_view()), name="delete-deduction"),

    path('upload-excel/', login_required(views.upload_excel_view), name="upload-excel"),

    path('signatories/', login_required(views.signatories_view), name="signatories"),
    path('signatories/all/', login_required(views.SignatoryAjaxDatatableView.as_view()), name="view-signatories"),
    path('signatories/create/', login_required(views.SignatoryCreateView.as_view()), name="create-signatory"),
    path('signatories/update/<int:pk>/', login_required(views.SignatoryUpdateView.as_view()), name="update-signatory"),
    path('signatories/delete/<int:pk>/', login_required(views.SignatoryDeleteView.as_view()), name="delete-signatory"),

]


