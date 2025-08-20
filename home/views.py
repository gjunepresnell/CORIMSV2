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
from django.db.models import Avg
from grantees.models import *
from application.models import *
from tuition.models import *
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

  #Dashboard Statistics
  new_count = GranteeProfile.objects.filter(grantee_status__grantee_status__icontains="New Grantee").count()
  continuing_count = GranteeProfile.objects.filter(grantee_status__grantee_status__icontains="Continuing Grantee").count()
  active_grantees = new_count + continuing_count

  pending_app = Application.objects.filter(status__app_status__icontains="Pending").count()
  doc_pending_review = Application.objects.filter(status__app_status__icontains="Incomplete Requirements").count()
  total_grantees = GranteeProfile.objects.count()

  #Dashboard Summary
  current_year = datetime.datetime.now().year
  current_sy = f"{current_year}-{current_year + 1}"
  prev_sy = f"{current_year - 1}-{current_year}"

  prev_sy_grantees = Application.objects.filter(schoolyr_approved=prev_sy).count()
  present_sy_continuing_grantees = Application.objects.filter(schoolyr_approved=current_sy).filter(profile__grantee_status=GranteeStatus.objects.get(grantee_status="Continuing Grantee")).count()

  retention_rate = round(prev_sy_grantees / present_sy_continuing_grantees * 100) if present_sy_continuing_grantees > 0 else 0

  college_graduates = Application.objects.filter( profile__grantee_status__grantee_status__iexact="Graduated",
    educ_level__educ_level__iexact="College").count()
  expected_college_grads = Application.objects.filter(educ_level__educ_level__icontains = "College").filter(educyr_level__in=['4', '5']).count()

  graduation_rate = round(college_graduates / expected_college_grads * 100) if expected_college_grads > 0 else 0

  terminated_grantees_current_year = Application.objects.filter(schoolyr_approved=current_sy, profile__grantee_status__grantee_status__icontains="Disconnected/Terminated").count()
  total_grantees_current_year = Application.objects.filter( schoolyr_approved=current_sy).count()

  termination_rate = round(terminated_grantees_current_year / total_grantees_current_year * 100) if total_grantees_current_year > 0 else 0

  complete_docs_current_year = Application.objects.filter(
    schoolyr_approved=current_sy, status__app_status__icontains="Complete").values('profile').distinct().count()

  doc_compliance_rate = round(complete_docs_current_year / total_grantees_current_year * 100) if total_grantees_current_year > 0 else 0

  ave_gwa_current_year = round(Application.objects.filter(schoolyr_approved=current_sy).aggregate(avg_gwa=Avg('gwa'))['avg_gwa'] or 0
  )

  grantees_complete_requirements_current_year = Application.objects.filter(schoolyr_approved=current_sy, status__app_status__icontains="Complete").values('profile').distinct().count()

  percent_delivered_educbenefit_grants = round(grantees_complete_requirements_current_year / total_grantees_current_year * 100) if total_grantees_current_year > 0 else 0

  # For Bar Graph
  programs = []
  active_count = []
  graduated_count = []
  terminated_count = []
  prog_count = []

  #For doughnut Program
  app_programs = Application.objects.distinct('program')
  for app in app_programs:
    count_new = Application.objects.filter(program=app.program).filter(profile__grantee_status=GranteeStatus.objects.get(grantee_status="New Grantee")).count()
    count_cont = Application.objects.filter(program=app.program).filter(profile__grantee_status=GranteeStatus.objects.get(grantee_status="Continuing Grantee")).count()
    active_total = count_new + count_cont

    graduated_total = Application.objects.filter(program=app.program).filter(profile__grantee_status=GranteeStatus.objects.get(grantee_status="Graduated")).count()
    terminated_total = Application.objects.filter(program=app.program).filter(profile__grantee_status=GranteeStatus.objects.get(grantee_status="Disconnected/Terminated")).count()

    prog_total = Application.objects.filter(program=app.program).count()

    programs.append(str(app.program)) 
    active_count.append(active_total)
    graduated_count.append(graduated_total)
    terminated_count.append(terminated_total)
    prog_count.append(prog_total)

  #For Doughnut educational level
  educlvl_count = []
  educ_lvl = []

  app_educ_lvl = Application.objects.distinct('educ_level')
  for edu in app_educ_lvl:
    educlvl_total = Application.objects.filter(educ_level=edu.educ_level).count()

    educ_lvl.append(str(edu.educ_level))
    educlvl_count.append(educlvl_total)

  context = {
    'segment' : 'Home',
    'options': get_settings(),
    'total_grantees': total_grantees,
    # 'total_grantees': total_grantees_current_year,
    'active_grantees': active_grantees,
    'pending_app': pending_app,
    'programs': programs,
    'active_count': active_count,
    'graduated_count': graduated_count,
    'terminated_count': terminated_count,
    'prog_count': prog_count,
    'educ_lvl': educ_lvl,
    'educlvl_count': educlvl_count,
    'retention_rate': retention_rate,
    'graduation_rate': graduation_rate,
    'termination_rate': termination_rate,
    'doc_compliance_rate': doc_compliance_rate,
    'ave_gwa_current_year': ave_gwa_current_year,
    'percent_delivered_educbenefit_grants': percent_delivered_educbenefit_grants,
    # 'college_graduates': college_graduates,
    # 'expected_college_grads': expected_college_grads,
    # 'prev_sy_grantees': prev_sy_grantees,
    # 'present_sy_continuing_grantees': present_sy_continuing_grantees,
    # 'current_sy': current_sy,
    # 'prev_sy': prev_sy,
    'doc_pending_review': doc_pending_review,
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
  

    # Program Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def programs_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Program',
    'uri' : 'programs',
    'options': get_settings(),
  }
  return render(request, template, context)

class ProgramAjaxDatatableView(AjaxDatatableView):
  model = Program
  title = 'Programs'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'program_name', 'visible': True, },
    {'name': 'program_description', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class ProgramCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = ProgramModelForm
  success_message = 'Program was successfully created.'
  success_url = reverse_lazy('programs')
  
  def get_context_data(self, **kwargs):
    ctx = super(ProgramCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Programs'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class ProgramUpdateView(BSModalUpdateView):
  model = Program
  template_name = 'layouts/form-data.html'
  form_class = ProgramModelForm
  success_message = 'Program was successfully updated.'
  success_url = reverse_lazy('programs')
  
  def get_context_data(self, **kwargs):
    ctx = super(ProgramUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Programs'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class ProgramDeleteView(BSModalDeleteView):
  model = Program
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Program was successfully deleted.'
  success_url = reverse_lazy('programs')
  
  def get_context_data(self, **kwargs):
    ctx = super(ProgramDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Programs'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.program_name 
    return ctx
  

    # Military Status Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def military_status_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Military Status',
    'uri' : 'military_status',
    'options': get_settings(),
  }
  return render(request, template, context)

class MilStatusAjaxDatatableView(AjaxDatatableView):
  model = MilStatus
  title = 'Military Status'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'mil_status', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class MilStatusCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = MilStatusModelForm
  success_message = 'Military Status was successfully created.'
  success_url = reverse_lazy('military_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(MilStatusCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Military Status'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class MilStatusUpdateView(BSModalUpdateView):
  model = MilStatus
  template_name = 'layouts/form-data.html'
  form_class = MilStatusModelForm
  success_message = 'Military Status was successfully updated.'
  success_url = reverse_lazy('military_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(MilStatusUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Military Status'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class MilStatusDeleteView(BSModalDeleteView):
  model = MilStatus
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Military Status was successfully deleted.'
  success_url = reverse_lazy('military_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(MilStatusDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Military Status'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.mil_status 
    return ctx
  

# AFPCAA Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def afpcaa_class_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'AFPCAA Classification',
    'uri' : 'afpcaa_class',
    'options': get_settings(),
  }
  return render(request, template, context)

class AFPCAAClassificationAjaxDatatableView(AjaxDatatableView):
  model = AFPCAAClassification
  title = 'AFPCAA Classification'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'afpcaa_classification', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class AFPCAAClassificationCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = AFPCAAClassificationModelForm
  success_message = 'AFPCAA Classification Status was successfully created.'
  success_url = reverse_lazy('afpcaa_class')
  
  def get_context_data(self, **kwargs):
    ctx = super(AFPCAAClassificationCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'AFPCAA Classification'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class AFPCAAClassificationUpdateView(BSModalUpdateView):
  model = AFPCAAClassification
  template_name = 'layouts/form-data.html'
  form_class = AFPCAAClassificationModelForm
  success_message = 'AFPCAA Classification was successfully updated.'
  success_url = reverse_lazy('afpcaa_class')
  
  def get_context_data(self, **kwargs):
    ctx = super(AFPCAAClassificationUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'AFPCAA Classification'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  

  
class AFPCAAClassificationDeleteView(BSModalDeleteView):
  model = AFPCAAClassification
  template_name = 'layouts/form-data-delete.html'
  success_message = 'AFPCAA Classification was successfully deleted.'
  success_url = reverse_lazy('afpcaa_class')
  
  def get_context_data(self, **kwargs):
    ctx = super(AFPCAAClassificationDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'AFPCAA Classification'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.afpcaa_classification 
    return ctx
  


# Educational Level Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def educ_level_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Educational Level',
    'uri' : 'educ_level',
    'options': get_settings(),
  }
  return render(request, template, context)

class EducLevelAjaxDatatableView(AjaxDatatableView):
  model = EducLevel
  title = 'Educational Level'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'educ_level', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class EducLevelCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = EducLevelModelForm
  success_message = 'Educational Level Status was successfully created.'
  success_url = reverse_lazy('educ_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducLevelCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Level'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class EducLevelUpdateView(BSModalUpdateView):
  model = EducLevel
  template_name = 'layouts/form-data.html'
  form_class = EducLevelModelForm
  success_message = 'Educational Level was successfully updated.'
  success_url = reverse_lazy('educ_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducLevelUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Level'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class EducLevelDeleteView(BSModalDeleteView):
  model = EducLevel
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Educational Level was successfully deleted.'
  success_url = reverse_lazy('educ_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducLevelDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Level'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.educ_level 
    return ctx
  

  
# Educational Grade Level Management
@login_required(login_url='login')
# @allowed_users(allowed_roles=['Super Administrator'])
def educ_grade_level_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Educational Grade Level',
    'uri' : 'educ_grade_level',
    'options': get_settings(),
  }
  return render(request, template, context)

class EducGradeLevelAjaxDatatableView(AjaxDatatableView):
  model = EducGradeLevel
  title = 'Educational Grade Level'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'educ_level', 'visible': True, },
    {'name': 'educ_grade_level', 'visible': True, },
    {'name': 'semester', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class EducGradeLevelCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = EducGradeLevelModelForm
  success_message = 'Educational Grade Level Status was successfully created.'
  success_url = reverse_lazy('educ_grade_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducGradeLevelCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Grade Level'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class EducGradeLevelUpdateView(BSModalUpdateView):
  model = EducGradeLevel
  template_name = 'layouts/form-data.html'
  form_class = EducGradeLevelModelForm
  success_message = 'Educational Level was successfully updated.'
  success_url = reverse_lazy('educ_grade_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducGradeLevelUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Level'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class EducGradeLevelDeleteView(BSModalDeleteView):
  model = EducGradeLevel
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Educational Level was successfully deleted.'
  success_url = reverse_lazy('educ_grade_level')
  
  def get_context_data(self, **kwargs):
    ctx = super(EducGradeLevelDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Educational Grade Level'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.educ_level 
    return ctx

# Application Status Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def app_status_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Educational Level',
    'uri' : 'app_status',
    'options': get_settings(),
  }
  return render(request, template, context)

class AppStatusAjaxDatatableView(AjaxDatatableView):
  model = AppStatus
  title = 'Application Status'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'app_status', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class AppStatusCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = AppStatusModelForm
  success_message = 'Application Status was successfully created.'
  success_url = reverse_lazy('app_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(AppStatusCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Application Status'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class AppStatusUpdateView(BSModalUpdateView):
  model = AppStatus
  template_name = 'layouts/form-data.html'
  form_class = AppStatusModelForm
  success_message = 'Application Status was successfully updated.'
  success_url = reverse_lazy('app_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(AppStatusUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Application Status'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class AppStatusDeleteView(BSModalDeleteView):
  model = AppStatus
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Application Status was successfully deleted.'
  success_url = reverse_lazy('app_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(AppStatusDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Application Status'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.app_status 
    return ctx
  

# Application Status Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def grantee_status_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Grantee Status',
    'uri' : 'grantee_status',
    'options': get_settings(),
  }
  return render(request, template, context)

class GranteeStatusAjaxDatatableView(AjaxDatatableView):
  model = GranteeStatus
  title = 'Grantee Status'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'grantee_status', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class GranteeStatusCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = GranteeStatusModelForm
  success_message = 'Grantee Status was successfully created.'
  success_url = reverse_lazy('grantee_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(GranteeStatusCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Grantee Status'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class GranteeStatusUpdateView(BSModalUpdateView):
  model = GranteeStatus
  template_name = 'layouts/form-data.html'
  form_class = GranteeStatusModelForm
  success_message = 'Grantee Status was successfully updated.'
  success_url = reverse_lazy('grantee_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(GranteeStatusUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Grantee Status'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class GranteeStatusDeleteView(BSModalDeleteView):
  model = GranteeStatus
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Grantee Status was successfully deleted.'
  success_url = reverse_lazy('grantee_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(GranteeStatusDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Grantee Status'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.grantee_status 
    return ctx
  

  
# TS Status Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def ts_status_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'Tuition & Stipend Status',
    'uri' : 'ts_status',
    'options': get_settings(),
  }
  return render(request, template, context)

class TSStatusAjaxDatatableView(AjaxDatatableView):
  model = TSStatus
  title = 'Tuition & Stipend Status'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'ts_status', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class TSStatusCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = TSStatusModelForm
  success_message = 'Tuition & Stipend Status was successfully created.'
  success_url = reverse_lazy('ts_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(TSStatusCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition & Stipend Status'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class TSStatusUpdateView(BSModalUpdateView):
  model = TSStatus
  template_name = 'layouts/form-data.html'
  form_class = TSStatusModelForm
  success_message = 'Tuition & Stipend Status was successfully updated.'
  success_url = reverse_lazy('ts_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(TSStatusUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition & Stipend Status'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class TSStatusDeleteView(BSModalDeleteView):
  model = TSStatus
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Tuition & Stipend Status was successfully deleted.'
  success_url = reverse_lazy('ts_status')
  
  def get_context_data(self, **kwargs):
    ctx = super(TSStatusDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition & Stipend Status'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.ts_status 
    return ctx
  



  
# School List Management
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator'])
def school_list_view(request):
  template = 'layouts/table.html'
  context = {
    'segment' : 'School List',
    'uri' : 'school_list',
    'options': get_settings(),
  }
  return render(request, template, context)

class SchoolListAjaxDatatableView(AjaxDatatableView):
  model = SchoolList
  title = 'School List'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'school_list', 'visible': True, },
    {'name': 'school_address', 'visible': True, },
    {'name': 'school_category', 'visible': True, },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', },
  ]
  
  def customize_row(self, row, obj):
    row['tools'] = '<div class="btn-group"><button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/%s/"><i class="fas fa-pencil-alt"></i> Edit</button><button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button></div>' % (row['pk'], row['pk'])
    return
  
class SchoolListCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = SchoolListModelForm
  success_message = 'List of School was successfully created.'
  success_url = reverse_lazy('school_list')
  
  def get_context_data(self, **kwargs):
    ctx = super(SchoolListCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'School List'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class SchoolListUpdateView(BSModalUpdateView):
  model = SchoolList
  template_name = 'layouts/form-data.html'
  form_class = SchoolListModelForm
  success_message = 'List of School was successfully updated.'
  success_url = reverse_lazy('school_list')
  
  def get_context_data(self, **kwargs):
    ctx = super(SchoolListUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'List of School'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx
  
class SchoolListDeleteView(BSModalDeleteView):
  model = SchoolList
  template_name = 'layouts/form-data-delete.html'
  success_message = 'List of School was successfully deleted.'
  success_url = reverse_lazy('school_list')
  
  def get_context_data(self, **kwargs):
    ctx = super(SchoolListDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'List of School Status'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = self.object.school_list 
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