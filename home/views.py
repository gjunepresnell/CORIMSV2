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
from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView
)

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

# User Management
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator', 'Applicant'])
def index(request):
  template = 'pages/index.html'
  context = {
    'segment' : 'Home',
    'options': get_settings(),
  }
  return render(request, template, context)

# User Management
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def users_view(request):
  template = 'pages/users/users.html'
  user = User.objects.all()
  context = {
    'segment' : 'Users',
    'uri' : 'users',
    'options': get_settings(),
    'users': user,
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
    row['tools'] = '<button type="button" class="btn btn-default dropdown-toggle" data-toggle="dropdown"><i class="fas fa-sliders-h"></i></button><div class="dropdown-menu"><a href="#" class="dropdown-item py-2 bs-modal update-data" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</a><a href="#" class="dropdown-item py-2 bs-modal change-password-data" data-form-url="change-password/%s/"><i class="fas fa-key"></i> Change Password</a><div class="dropdown-divider"></div><a href="#" class="dropdown-item py-2 text-danger bs-modal delete-data" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</a></div>' % (obj.user.id, obj.user.id, obj.user.id)
    return

# Rank Management
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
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
  
class RankCreateView(BSModalCreateView):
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
# @allowed_users(allowed_roles=['Super Administrator'])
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
# @allowed_users(allowed_roles=['Super Administrator'])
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
  

    # Office Management
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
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
  template = 'pages\profile.html'
  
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
  
      }
      messages.error(request, 'Please correct the error below.')
  else:
    profile = Profile.objects.get(user=int(uid))
    if profile:
      profileForm = UpdateMyProfileForm(instance=profile)
    else:
      profileForm = UpdateMyProfileForm()
    context = {
      'title' : 'Profile',
      'uri' : 'profile',
      'options': get_settings(),
      'form' : form,
      'profileForm' : profileForm,
      
    }
  
  return render(request, template, context)


class ProfileUpdateView(BSModalUpdateView):
  model = User
  template_name = 'user/update_user.html'
  form_class = ProfileUserChangePassForm
  success_message = 'Change Pass was successfully updated.'
  success_url = reverse_lazy('login')
