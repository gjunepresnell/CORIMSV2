import datetime
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.http import HttpResponse
from .forms import *
from .functions import *
from .decorators import *
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView
)
from django.db.models import Avg, Sum
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin

def is_ajax(meta):
  if 'HTTP_X_REQUESTED_WITH' not in meta:
    return False
  if meta['HTTP_X_REQUESTED_WITH'] == 'XMLHttpRequest':
    return True
  return False

# Create your views here.

class UserLoginView(LoginView):
  redirect_authenticated_user = True
  template_name = 'pages/sign-in.html'
  form_class = LoginForm
  
  def get_success_url(self):
    return reverse_lazy('index')
  
  def form_invalid(self, form):
    # messages.error(self.request,'Invalid username or password')
    return self.render_to_response(self.get_context_data(form=form))
  
  def get_context_data(self, **kwargs):
    ctx = super(UserLoginView, self).get_context_data(**kwargs)
    ctx['title'] = 'Login'
    ctx['options'] = get_settings()
    return ctx

def user_logout_view(request):
  logout(request)
  return redirect('login')



# Settings
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def settings(request):
  template = 'pages/settings.html'
  
  colors = [
    "primary",
    "secondary",
    "info",
    "success",
    "danger",
    "indigo",
    "purple",
    "pink",
    "navy",
    "lightblue",
    "teal",
    "cyan",
    "gray-dark",
    "gray",
    "light",
    "warning",
    "orange",
  ]
  
  options = Option.objects.first()
  form = OptionForm(instance=options)
  if request.method == 'POST':
    form = OptionForm(request.POST, request.FILES, instance=options)
    if form.is_valid():
      
      form.save()
  
      messages.success(request, 'Registration successful!')
      return redirect('settings')
    else:
      context = {
        'title' : 'System Settings',
        'uri' : 'settings',
        'options': get_settings(),
        'form' : form,
        'colors' : colors,
      
      }
      messages.error(request, 'Please correct the error below.')
  else:
    context = {
      'title' : 'System Settings',
      'uri' : 'settings',
      'options': get_settings(),
      'form' : form,
      'colors' : colors,
      
    }
  
  
  return render(request, template, context)

# User Management
@login_required(login_url='login')
#@allowed_users(allowed_roles=['Super Administrator', 'Applicant'])
def index(request):
  template = 'pages/index.html'


  context = {
    'segment' : 'Home',
    'options': get_settings(),

  }
  return render(request, template, context)

# User Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def users_view(request):
  template = 'layouts/table-modal-lg.html'
  context = {
    'segment' : 'Users',
    'uri' : 'users',
    'options': get_settings(),
  }
  return render(request, template, context)


class UserAjaxDatatableView(AjaxDatatableView):
  model = Profile
  title = 'Users'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'picture', 'title': 'Pic', 'searchable': False, 'orderable': False, 'visible': True, 'className': 'text-center', },
    {'name': 'username', 'title': 'Username', 'foreign_field': 'user__username',  'visible': True, 'className': 'text-center', },
    {'name': 'first_name', 'title': 'First Name', 'foreign_field': 'user__first_name',  'visible': True, 'className': 'text-center', },
    {'name': 'last_name', 'title': 'Last Name', 'foreign_field': 'user__last_name',  'visible': True, 'className': 'text-center', },
    {'name': 'email', 'title': 'Email', 'foreign_field': 'user__email',  'visible': True, 'className': 'text-center', },
    {'name': 'office', 'title': 'Office',  'visible': True, 'className': 'text-center', },
    {'name': 'role', 'title': 'Role', 'searchable': False, 'orderable': False,  'visible': True, 'className': 'text-center', },
    {'name': 'is_active', 'title': 'Active', 'foreign_field': 'user__is_active',  'visible': True, 'className': 'text-center', },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'
    # row['tools'] = '<button type="button" class="btn btn-default dropdown-toggle" data-toggle="dropdown"><i class="fas fa-sliders-h"></i></button><div class="dropdown-menu"><a href="#" class="dropdown-item py-2 bs-modal update-data" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</a><a href="#" class="dropdown-item py-2 bs-modal change-password-data" data-form-url="change-password/%s/"><i class="fas fa-key"></i> Change Password</a><div class="dropdown-divider"></div><a href="#" class="dropdown-item py-2 text-danger bs-modal delete-data" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</a></div>' % (obj.user.id, obj.user.id, obj.user.id)
    row['tools'] = (
    '<div class="dropdown">'
    '<button class="btn dropdown-toggle" type="button" data-bs-toggle="dropdown" aria-expanded="false">'
    '<i class="fas fa-sliders-h"></i></button>'
    '<ul class="dropdown-menu">'
    '<li><a class="dropdown-item bs-modal update-data" href="#" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</a></li>'
    '<li><a class="dropdown-item change-password-data" href="change-password/%s/"><i class="fas fa-key"></i> Change Password</a></li>'
    '<li><a class="dropdown-item text-danger bs-modal delete-data" href="#" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</a></li>'
    '</ul></div>'
) % (obj.user.id, obj.user.id, obj.user.id)
    return
  
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def create_user(request):
  template = 'pages/users/form_user.html'
  form = CreateUserForm2()
  profileForm = ProfileForm()
  
  if request.method == 'POST':
    form = CreateUserForm2(request.POST)
    profileForm = ProfileForm(request.POST, request.FILES)
    if form.is_valid() and profileForm.is_valid():
      if not is_ajax(request.META):
        user = form.save()
        user_object = User.objects.get(pk=user.id)
        
        profile = Profile.objects.get(user=int(user.id))
        profileForm = ProfileForm(request.POST, request.FILES, instance=profile)
        p = profileForm.save(commit=False)
        p.user_id = user.id
        p.save()
      messages.success(request, 'User details was successfully added!')
      return redirect('users')
    else:
      messages.error(request, 'Please correct the error.')
  context = {
    'options': get_settings(),
    'form' : form,
    'profileForm' : profileForm,
    'segment' : 'User',
    'mode' : 'Create',    
  }
  return render(request, template, context)

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def update_user(request, pk):
  template = 'pages/users/form_user.html'
  from django.shortcuts import get_object_or_404
  user = get_object_or_404(User, id=pk)
  form = UpdateUserForm(instance=user)
  profile = Profile.objects.get(user=int(user.id))
  profileForm = ProfileForm(instance=profile)
  
  if request.method == 'POST':
    form = UpdateUserForm(request.POST, instance=user)
    profileForm = ProfileForm(request.POST, request.FILES, instance=profile)
    if form.is_valid() and profileForm.is_valid():
      if not is_ajax(request.META):
        form.save()
        profileForm.save()
      messages.success(request, 'User details was successfully updated!')
      return redirect('users')
    else:
      messages.error(request, 'Please correct the error.')
  context = {
    'options': get_settings(),
    'form' : form,
    'profileForm' : profileForm,
    'segment' : 'User',
    'mode' : 'Update',    
  }
  return render(request, template, context)
  
class UserDeleteView(BSModalDeleteView):
  model = User
  template_name = 'layouts/form-data-delete.html'
  success_message = 'User was successfully deleted.'
  success_url = reverse_lazy('users')
  
  def get_context_data(self, **kwargs):
    ctx = super(UserDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'User'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.profile
    return ctx

@login_required(login_url='login')
# @allowed_users(allowed_roles=['System Administrator'])
def change_password_user(request, pk):
  template = 'pages/users/change-password.html'
 
  user = User.objects.get(id=pk)
  form = SetPasswordForm(user=user)
  if request.method == 'POST':
    form = SetPasswordForm(user=user, data=request.POST)
    if form.is_valid():
      if not is_ajax(request.META):
        form.save()
      messages.success(request, 'Password successfully updated!')
      return redirect('users')
    else:
      messages.error(request, 'Please correct the error below.')
  context = {
    'options': get_settings(),
    'form' : form,
    'segment' : 'User',
    'mode' : 'Change Password',    
  }
  return render(request, template, context)



@login_required(login_url='login')
def user_change_password(request):
    template = 'pages/users/change-password.html'
    user = request.user
    form = PasswordChangeForm(user=user)
    if request.method == 'POST':
        form = PasswordChangeForm(user=user, data=request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, form.user)  # Keep user logged in
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the error below.')
    context = {
        'options': get_settings(),
        'form': form,
        'segment': 'User',
        'mode': 'Change Password',
        'full_name': f"{user.first_name} {user.last_name}",
    }
    return render(request, template, context)
   
# Rank Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def ranks_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Ranks',
    'uri' : 'ranks',
    'options': get_settings(),
  }
  return render(request, template, context)

class RankAjaxDatatableView(AjaxDatatableView):
  model = Rank
  title = 'Ranks'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'rank', 'visible': True, },
    {'name': 'rank_full', 'visible': True, },
    {'name': 'grade', 'visible': True, 'className': 'text-center', },
    {'name': 'type', 'visible': True, 'className': 'text-center', },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    if(row['type'] in ['Officer', 'EP']):
      row['grade'] = f"{row['type'][0]}-{row['grade']}"
    return


class RankCreateView(LoginRequiredMixin, BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = RankModelForm
  success_message = 'Rank was successfully created.'
  success_url = reverse_lazy('ranks')
  
  def get_context_data(self, **kwargs):
    ctx = super(RankCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Rank'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class RankUpdateView(BSModalUpdateView):
  model = Rank
  template_name = 'layouts/form-data.html'
  form_class = RankModelForm
  success_message = 'Rank was successfully updated.'
  success_url = reverse_lazy('ranks')
  
  def get_context_data(self, **kwargs):
    ctx = super(RankUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Rank'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class RankDeleteView(BSModalDeleteView):
  model = Rank
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Rank was successfully deleted.'
  success_url = reverse_lazy('ranks')
  
  def get_context_data(self, **kwargs):
    ctx = super(RankDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Rank'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.rank 
    return ctx
  
# Office Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def offices_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Offices',
    'uri' : 'offices',
    'options': get_settings(),
  }
  return render(request, template, context)

class OfficeAjaxDatatableView(AjaxDatatableView):
  model = Office
  title = 'Offices'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'office', 'visible': True, },
    {'name': 'office_name', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class OfficeCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = OfficeModelForm
  success_message = 'Office was successfully created.'
  success_url = reverse_lazy('offices')
  
  def get_context_data(self, **kwargs):
    ctx = super(OfficeCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Office'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class OfficeUpdateView(BSModalUpdateView):
  model = Office
  template_name = 'layouts/form-data.html'
  form_class = OfficeModelForm
  success_message = 'Office was successfully updated.'
  success_url = reverse_lazy('offices')
  
  def get_context_data(self, **kwargs):
    ctx = super(OfficeUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Office'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class OfficeDeleteView(BSModalDeleteView):
  model = Office
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Office was successfully deleted.'
  success_url = reverse_lazy('offices')
  
  def get_context_data(self, **kwargs):
    ctx = super(OfficeDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Office'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.office 
    return ctx
  

  # Office Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def bos_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'BOS',
    'uri' : 'bos',
    'options': get_settings(),
  }
  return render(request, template, context)

class BOSAjaxDatatableView(AjaxDatatableView):
  model = BOS
  title = 'BOS'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'bos', 'visible': True, },
    {'name': 'ms', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class BOSCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = BOSModelForm
  success_message = 'BOS was successfully created.'
  success_url = reverse_lazy('bos')
  
  def get_context_data(self, **kwargs):
    ctx = super(BOSCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'BOS'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class BOSUpdateView(BSModalUpdateView):
  model = BOS
  template_name = 'layouts/form-data.html'
  form_class = BOSModelForm
  success_message = 'BOS was successfully updated.'
  success_url = reverse_lazy('bos')
  
  def get_context_data(self, **kwargs):
    ctx = super(BOSUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'BOS'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class BOSDeleteView(BSModalDeleteView):
  model = BOS
  template_name = 'layouts/form-data-delete.html'
  success_message = 'BOS was successfully deleted.'
  success_url = reverse_lazy('bos')
  
  def get_context_data(self, **kwargs):
    ctx = super(BOSDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'BOS'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.bos 
    return ctx
  

    # Role Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def roles_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Role',
    'uri' : 'roles',
    'options': get_settings(),
  }
  return render(request, template, context)

class RoleAjaxDatatableView(AjaxDatatableView):
  model = Role
  title = 'Roles'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'role', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class RoleCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = RoleModelForm
  success_message = 'Role was successfully created.'
  success_url = reverse_lazy('roles')
  
  def get_context_data(self, **kwargs):
    ctx = super(RoleCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Role'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class RoleUpdateView(BSModalUpdateView):
  model = Role
  template_name = 'layouts/form-data.html'
  form_class = RoleModelForm
  success_message = 'Role was successfully updated.'
  success_url = reverse_lazy('roles')
  
  def get_context_data(self, **kwargs):
    ctx = super(RoleUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Role'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class RoleDeleteView(BSModalDeleteView):
  model = Role
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Role was successfully deleted.'
  success_url = reverse_lazy('roles')
  
  def get_context_data(self, **kwargs):
    ctx = super(RoleDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Roles'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.role 
    return ctx
  

  

@login_required(login_url='login')
def profile(request):
  uid = request.user.id
  user = User.objects.get(id=int(uid))
  form = UpdateMyUserForm(instance=user)
  template = 'pages/profile.html'
  
  
  if request.method == 'POST':
    form = UpdateMyUserForm(request.POST, instance=user)
    profile = Profile.objects.get(user=int(uid))
    if profile:
      profileForm = UpdateMyProfileForm(request.POST, request.FILES, instance=profile)
    else:
      profileForm = UpdateMyProfileForm(request.POST, request.FILES)
    if form.is_valid() and profileForm.is_valid():
      form.save()
      profileForm.save()
  
      messages.success(request, 'Profile updated successfully!')
      return redirect('profile')
    else:
      context = {
        'title' : 'Profile',
        'uri' : 'profile',
        'options': get_settings(),
        'form' : form,
        'profileForm' : profileForm,
        'profile': profile,
        'role': profile.role,
  
      }
      messages.error(request, 'Please correct the error below.')
  else:
    profile = Profile.objects.filter(user=uid).first()
    if profile:
        profileForm = UpdateMyProfileForm(instance=profile)
    else:
        profileForm = UpdateMyProfileForm()
    context = {
    'title': 'Profile',
    'uri': 'profile',
    'options': get_settings(),
    'form': form,
    'profileForm': profileForm,
    'profile': profile,
  }
  
  return render(request, template, context)


class ProfileUpdateView(BSModalUpdateView):
  model = User
  template_name = 'pages/users/change-password.html'
  form_class = ProfileUserChangePassForm
  success_message = 'Change Pass was successfully updated.'
  success_url = reverse_lazy('login')

  context = {
    'segment': 'Profile',
    'mode': 'Change Password',
    # 'options': get_settings(),
  }

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def employees_view(request):
  template = 'layouts/table-modal-lg.html'
  context = {
    'segment' : 'Employees',
    'uri' : 'employees',
    'options': get_settings(),
  }
  return render(request, template, context)

class EmployeeAjaxDatatableView(AjaxDatatableView):
  model = Employee
  title = 'Employees'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'employee_id', 'visible': True, },
    {'name': 'first_name', 'visible': True, },
    {'name': 'last_name', 'visible': True, },
    {'name': 'rank', 'visible': True, },
    {'name': 'office', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = (
      '<div class="btn-group">'
      '<a href="/employees/%s/" class="btn btn-sm btn-success mb-0"><i class="fas fa-eye"></i> View</a>'
      '<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button>'
      '<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button>'
      '</div>'
    ) % (row['pk'], row['pk'], row['pk'])
    return row

class EmployeeCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = EmployeeModelForm
  success_message = 'Employee was successfully created.'
  success_url = reverse_lazy('employees')
  
  def get_context_data(self, **kwargs):
    ctx = super(EmployeeCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Employee'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  

class EmployeeUpdateView(BSModalUpdateView):
  model = Employee
  template_name = 'layouts/form-data.html'
  form_class = EmployeeModelForm
  success_message = 'Employee was successfully updated.'
  success_url = reverse_lazy('employees')
  
  def get_context_data(self, **kwargs):
    ctx = super(EmployeeUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Employee'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  

class EmployeeDeleteView(BSModalDeleteView):
  model = Employee
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Employee was successfully deleted.'
  success_url = reverse_lazy('employees')
  
  def get_context_data(self, **kwargs):
    ctx = super(EmployeeDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Employee'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = f"{self.object.first_name} {self.object.last_name}"
    return ctx

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def employee_view(request, pk):
  from django.shortcuts import get_object_or_404
  template = 'pages/employees/view.html'
  employee = get_object_or_404(Employee, pk=pk)
  deductions = Deduction.objects.filter(employee=employee)
  total_count = deductions.count()
  total_amount = deductions.aggregate(total=Sum('amount'))['total'] or 0
  deduction_types = DeductionType.objects.all().order_by('deduction_type')
  context = {
    'segment': employee.employee_id,
    'employee': employee,
    'total_count': total_count,
    'total_amount': total_amount,
    'deduction_types': deduction_types,
    'year_choices': list(range(1990, datetime.date.today().year + 2)),
    'options': get_settings(),
  }
  return render(request, template, context)


_MONTH_NAMES = {
  str(i): n for i, n in enumerate(
    ['January','February','March','April','May','June',
     'July','August','September','October','November','December'], 1)
}

def _month_year_range_q(month_from, year_from, month_to, year_to):
  """Return a Q object filtering records whose (year, month) falls in the given range.
  Handles month stored as a numeric string ('8') OR a full name ('August')."""
  from django.db.models import Q
  mf, yf = int(month_from), int(year_from)
  mt, yt = int(month_to), int(year_to)
  q = Q()
  for y in range(yf, yt + 1):
    m_start = mf if y == yf else 1
    m_end   = mt if y == yt else 12
    month_values = []
    for m in range(m_start, m_end + 1):
      month_values.append(str(m))           # numeric: '8'
      month_values.append(_MONTH_NAMES[str(m)])  # name: 'August'
    q |= Q(year=str(y), month__in=month_values)
  return q


class EmployeeDeductionAjaxDatatableView(AjaxDatatableView):
  model = Deduction
  title = 'Deductions'

  initial_order = [['id', 'asc'], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'deduction_type', 'visible': True, },
    {'name': 'amount', 'visible': True, },
    {'name': 'date', 'visible': True, },
    {'name': 'month', 'visible': True, },
    {'name': 'year', 'visible': True, },
    {'name': 'receipt_number', 'visible': True, },
  ]

  def get_initial_queryset(self, request=None):
    pk = self.kwargs.get('pk')
    qs = Deduction.objects.filter(employee_id=pk)
    date_from = self.request.POST.get('date_from')
    date_to   = self.request.POST.get('date_to')
    deduction_type = self.request.POST.get('deduction_type')
    if date_from and date_to:
      df  = datetime.date.fromisoformat(date_from)
      dt_ = datetime.date.fromisoformat(date_to)
      qs = qs.filter(_month_year_range_q(str(df.month), str(df.year), str(dt_.month), str(dt_.year)))
    elif date_from:
      df = datetime.date.fromisoformat(date_from)
      qs = qs.filter(_month_year_range_q(str(df.month), str(df.year), '12', str(datetime.date.today().year + 1)))
    elif date_to:
      dt_ = datetime.date.fromisoformat(date_to)
      qs = qs.filter(_month_year_range_q('1', '1990', str(dt_.month), str(dt_.year)))
    if deduction_type:
      qs = qs.filter(deduction_type_id=deduction_type)
    return qs

  def customize_row(self, row, obj):
    return row

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def employee_deductions_print_view(request, pk):
  from django.shortcuts import get_object_or_404
  employee = get_object_or_404(Employee, pk=pk)
  qs = Deduction.objects.filter(employee=employee).select_related('deduction_type').order_by('year', 'date')
  date_from = request.GET.get('date_from')
  date_to   = request.GET.get('date_to')
  deduction_type = request.GET.get('deduction_type')
  if date_from and date_to:
    df  = datetime.date.fromisoformat(date_from)
    dt_ = datetime.date.fromisoformat(date_to)
    qs = qs.filter(_month_year_range_q(str(df.month), str(df.year), str(dt_.month), str(dt_.year)))
  elif date_from:
    df = datetime.date.fromisoformat(date_from)
    qs = qs.filter(_month_year_range_q(str(df.month), str(df.year), '12', str(datetime.date.today().year + 1)))
  elif date_to:
    dt_ = datetime.date.fromisoformat(date_to)
    qs = qs.filter(_month_year_range_q('1', '1990', str(dt_.month), str(dt_.year)))
  if deduction_type:
    qs = qs.filter(deduction_type_id=deduction_type)
  deduction_type_label = ''
  if deduction_type:
    dt_obj = DeductionType.objects.filter(pk=deduction_type).first()
    if dt_obj:
      deduction_type_label = dt_obj.deduction_type
  _df_label = datetime.date.fromisoformat(date_from).strftime('%B %Y') if date_from else 'All'
  _dt_label = datetime.date.fromisoformat(date_to).strftime('%B %Y') if date_to else 'All'
  prepared_by = Signatory.objects.select_related('rank', 'bos').filter(signatory_name='Prepared by', is_active=True).first()
  certified_by = Signatory.objects.select_related('rank', 'bos').filter(signatory_name='Certified by', is_active=True).first()
  context = {
    'employee': employee,
    'deductions': qs,
    'date_from_label': _df_label,
    'date_to_label': _dt_label,
    'deduction_type_label': deduction_type_label or 'All Types',
    'total_amount': qs.aggregate(total=Sum('amount'))['total'] or 0,
    'prepared_by': prepared_by,
    'certified_by': certified_by,
  }
  return render(request, 'pages/employees/print.html', context)

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def deductions_view(request):
  template = 'layouts/table-modal-lg.html'
  context = {
    'segment' : 'Deductions',
    'uri' : 'deductions',
    'options': get_settings(),
  }
  return render(request, template, context)

class DeductionAjaxDatatableView(AjaxDatatableView):
  model = Deduction
  title = 'Deductions'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'employee', 'foreign_field': 'employee__employee_id', 'visible': True, },
    {'name': 'full_name', 'title': 'Full Name', 'placeholder': True, 'searchable': False, 'orderable': False, 'visible': True, },
    {'name': 'deduction_type', 'visible': True, },
    {'name': 'amount', 'visible': True, },
    {'name': 'date', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['employee'] = obj.employee.employee_id
    row['full_name'] = f"{obj.employee.last_name}, {obj.employee.first_name}" + (f" {obj.employee.middle_name}" if obj.employee.middle_name else "")
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return row
  
class DeductionCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = DeductionModelForm
  success_message = 'Deduction was successfully created.'
  success_url = reverse_lazy('deductions')
  
  def get_context_data(self, **kwargs):
    ctx = super(DeductionCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Deduction'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class DeductionUpdateView(BSModalUpdateView):
  model = Deduction
  template_name = 'layouts/form-data.html'
  form_class = DeductionModelForm
  success_message = 'Deduction was successfully updated.'
  success_url = reverse_lazy('deductions')
  
  def get_context_data(self, **kwargs):
    ctx = super(DeductionUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Deduction'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class DeductionDeleteView(BSModalDeleteView):
  model = Deduction
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Deduction was successfully deleted.'
  success_url = reverse_lazy('deductions')
  
  def get_context_data(self, **kwargs):
    ctx = super(DeductionDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Deduction'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = f"{self.object.deduction_type} - {self.object.amount}"
    return ctx


@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def upload_excel_view(request):
  import openpyxl
  from datetime import datetime as dt

  template = 'pages/upload_excel.html'
  context = {
    'segment': 'Upload Excel',
    'options': get_settings(),
    'errors': [],
    'success_count': 0,
  }

  if request.method == 'POST' and request.FILES.get('excel_file'):
    excel_file = request.FILES['excel_file']

    if not excel_file.name.endswith(('.xlsx', '.xls')):
      messages.error(request, 'Please upload a valid Excel file (.xlsx or .xls).')
      return render(request, template, context)

    try:
      wb = openpyxl.load_workbook(excel_file)
      ws = wb.active
    except Exception as e:
      messages.error(request, f'Could not read Excel file: {e}')
      return render(request, template, context)

    errors = []
    success_count = 0

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
      if not any(row):
        continue

      try:
        full_name         = str(row[0]).strip() if row[0] is not None else ''
        rank_abbr         = str(row[1]).strip() if row[1] is not None else ''
        employee_id       = str(row[2]).strip() if row[2] is not None else ''
        deduction_type_name = str(row[3]).strip() if row[3] is not None else ''
        amount            = row[4]
        date_val          = row[5]
        month_val         = str(row[6]).strip() if row[6] is not None else ''
        year_val          = str(row[7]).strip() if row[7] is not None else ''
        receipt_number    = str(row[8]).strip() if row[8] is not None else ''

        # Validate required fields
        if not employee_id:
          errors.append(f'Row {row_num}: Employee ID is required.')
          continue
        if not full_name:
          errors.append(f'Row {row_num}: Full Name is required.')
          continue
        if not deduction_type_name:
          errors.append(f'Row {row_num}: Deduction Type is required.')
          continue
        if amount is None:
          errors.append(f'Row {row_num}: Amount is required.')
          continue
        if date_val is None:
          errors.append(f'Row {row_num}: Date is required.')
          continue

        # Parse Full Name: "Last Name, First Name, Middle Name, Ext Name"
        name_parts = [p.strip() for p in full_name.split(',')]
        last_name   = name_parts[0] if len(name_parts) > 0 else ''
        first_name  = name_parts[1] if len(name_parts) > 1 else ''
        middle_name = name_parts[2] if len(name_parts) > 2 else ''
        ext_name    = name_parts[3] if len(name_parts) > 3 else ''

        # Lookup Rank
        rank_obj = None
        if rank_abbr:
          rank_obj = Rank.objects.filter(rank__iexact=rank_abbr).first()
          if not rank_obj:
            errors.append(f'Row {row_num}: Rank "{rank_abbr}" not found; employee saved without rank.')

        # Get or create Employee
        employee, _ = Employee.objects.update_or_create(
          employee_id=employee_id,
          defaults={
            'first_name': first_name,
            'last_name': last_name,
            'middle_name': middle_name or None,
            'ext_name': ext_name or None,
            'rank': rank_obj,
            'updated_by': request.user,
          }
        )

        # Lookup DeductionType
        try:
          deduction_type_obj = DeductionType.objects.get(deduction_type__iexact=deduction_type_name)
        except DeductionType.DoesNotExist:
          errors.append(f'Row {row_num}: Deduction Type "{deduction_type_name}" not found. Row skipped.')
          continue

        # Parse date
        if isinstance(date_val, dt):
          date_obj = date_val.date()
        elif hasattr(date_val, 'year'):
          date_obj = date_val
        elif isinstance(date_val, str):
          parsed = None
          for fmt in ('%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y'):
            try:
              parsed = dt.strptime(date_val, fmt).date()
              break
            except ValueError:
              pass
          if parsed is None:
            errors.append(f'Row {row_num}: Invalid date "{date_val}". Use YYYY-MM-DD or MM/DD/YYYY.')
            continue
          date_obj = parsed
        else:
          errors.append(f'Row {row_num}: Invalid date value.')
          continue

        # Create Deduction (allow multiple entries per employee + month + year)
        Deduction.objects.create(
          employee=employee,
          month=month_val,
          year=year_val,
          deduction_type=deduction_type_obj,
          amount=amount,
          date=date_obj,
          receipt_number=receipt_number or None,
          updated_by=request.user,
        )
        success_count += 1

      except Exception as e:
        errors.append(f'Row {row_num}: Unexpected error - {e}')

    context['errors'] = errors
    context['success_count'] = success_count
    if success_count:
      messages.success(request, f'{success_count} record(s) successfully imported.')
    if errors:
      messages.warning(request, f'{len(errors)} row(s) had issues. See details below.')

  return render(request, template, context)

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def signatories_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Signatories',
    'uri' : 'signatories',
    'options': get_settings(),
  }
  return render(request, template, context)

class SignatoryAjaxDatatableView(AjaxDatatableView): 
  model = Signatory
  title = 'Signatories'
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'
  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'name', 'visible': True, },
    {'name': 'position', 'visible': True, },
    {'name': 'rank', 'visible': True, },
    {'name': 'afpos', 'visible': True, },
    {'name': 'bos', 'visible': True, },
    {'name': 'signatory_name', 'title': 'Signatory Name', 'placeholder': True, 'searchable': False, 'orderable': False, 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]

  def customize_row(self, row, obj):
    row['signatory_name'] = obj.signatory_name
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])

class SignatoryCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = SignatoryModelForm
  success_message = 'Signatory was successfully created.'
  success_url = reverse_lazy('signatories')

  def get_context_data(self, **kwargs):
    ctx = super(SignatoryCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Signatory'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class SignatoryUpdateView(BSModalUpdateView):
  model = Signatory
  template_name = 'layouts/form-data.html'
  form_class = SignatoryModelForm
  success_message = 'Signatory was successfully updated.'
  success_url = reverse_lazy('signatories')

  def get_context_data(self, **kwargs):
    ctx = super(SignatoryUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Signatory'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx

class SignatoryDeleteView(BSModalDeleteView):
  model = Signatory
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Signatory was successfully deleted.'
  success_url = reverse_lazy('signatories')

  def get_context_data(self, **kwargs):
    ctx = super(SignatoryDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Signatory'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.name
    return ctx
