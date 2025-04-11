from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from .models import *
from .forms import *
from django import forms

from home.functions import *
from django.contrib import messages
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from ajax_datatable.views import AjaxDatatableView
from django.contrib.auth.models import Permission
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.utils.dateparse import parse_date
from django.utils import timezone
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalReadView,
  BSModalDeleteView
)
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from datetime import datetime
from django.views.generic import ListView
from django.views.generic.edit import (
  CreateView, UpdateView
)
from phil_loc.models import PhAddress
from .models import *
from django.urls import reverse


#Grantees view==========================================================
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def grantee(request):
  form_class = GranteeListForm
  template = 'pages/grantee.html'
  context = {
    'form': form_class,
    'title' : 'Grantee',
    'uri' : 'grantee',
    'options': get_settings(),
    
  }
  return render(request, template, context)


class GranteeAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantee'
  
  initial_order = ["id", "asc"], 
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    # AjaxDatatableView.render_row_tools_column_def(),
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'full_name', 'visible': True, 'title': 'Full Name', 'className': 'text-center', },
    {'name': 'grantee_afpcaa', 'visible': True, 'width': '250px' },
    {'name': 'grantee_guardian', 'visible': True, 'width': '250px' },
    {'name': 'sex', 'visible': True, 'width': '250px' },
    {'name': 'dob', 'visible': True, 'width': '250px' },
    {'name': 'complete_address', 'visible': True, 'width': '250px' },
    {'name': 'cp_number', 'visible': True, 'width': '250px' },
    {'name': 'civil_status', 'visible': True, 'width': '250px' },
    {'name': 'region', 'visible': True, 'width': '250px' },
    {'name': 'province', 'visible': True, 'width': '250px' },
    {'name': 'grantee_status', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },
    
  ]
  
  
  def customize_row(self, row, obj):
   
    row['tools'] = (
    '<a href="update/%s/" class="btn btn-xs btn-primary" type="button" name="button">'
    '<i class="fas fa-pencil-alt"></i> Edit</a>&nbsp;'
    '<button type="button" class="delete-data bs-modal btn btn-xs btn-danger" data-form-url="delete/%s/"><i class="fas fa-trash"></i> Delete</button>&nbsp;'
    '<a href="view-participants/%s/" class="btn btn-xs btn-success" type="button" name="button">'
    '<i class="far fa-eye"></i> View</a>&nbsp;'
    ) % (obj.unique_id, obj.unique_id, obj.unique_id)
    
    return


#========================= Create Grantee ======================================
class GranteeCreateView(BSModalCreateView):
    template_name = 'pages/grantees/create_grantee.html'
    form_class = GranteeProfileForm
    success_message = 'Grantee was successfully created.'
    success_url = reverse_lazy('grantee')

    def get_context_data(self, **kwargs):
      ctx = super(GranteeCreateView, self).get_context_data(**kwargs)
      ctx['segment'] = 'grantee'
      ctx['mode'] = 'Create'
      ctx['options'] = get_settings()
      return ctx


def ajax_load_provinces(request):
    region_id = request.GET.get('region_id')
    provinces = Province.objects.filter(reg_code=region_id).values('id', 'name')
    return JsonResponse(list(provinces), safe=False)

def ajax_load_municipalities(request):
    province_id = request.GET.get('province_id')
    municipalities = Municipality.objects.filter(prov_code=province_id).values('id', 'name')
    return JsonResponse(list(municipalities), safe=False)

def ajax_load_barangays(request):
    municipality_id = request.GET.get('municipality_id')
    barangays = Barangay.objects.filter(city_mun_code=municipality_id).values('id', 'name')
    return JsonResponse(list(barangays), safe=False)


# Create a new address
# address = PhAddress.objects.create(
#     country='PH',
#     region=region_instance,
#     province=province_instance,
#     municipality=municipality_instance,
#     barangay_district=barangay_instance,
#     unit_home_street='123 Example Street',
#     zip_code=1234
# )
def save(self, commit=True):
        instance = super().save(commit=False)

        # Assign address-related fields directly to the instance
        instance.region = self.cleaned_data['region']
        instance.province = self.cleaned_data['province']
        instance.municipality = self.cleaned_data['municipality']
        instance.barangay = self.cleaned_data['barangay']
        

        if commit:
            instance.save()
        
        return instance


def form_valid(self, form):
       
    # Check if the start date is in the past
        self.object = form.save()
        messages.success(self.request, "Grantee has been successfully created.")
        return super(GranteeCreateView, self).form_valid(form)

      
def get_success_url(self):
  return reverse_lazy('view-grantee')  # Redirect after saving

#========================= Update Grantee ======================================
class GranteeUpdateView(UpdateView):

  def get_context_data(self, **kwargs):
    ctx = super(GranteeUpdateView, self).get_context_data(**kwargs)
    ctx['named_formsets'] = self.get_named_formsets()
    ctx['uri'] = 'update-grantee'
    ctx['options'] = get_settings()
    ctx['title'] = 'Update Grantee'
    
    return ctx

  def get_object(self, queryset=None):
    return get_object_or_404(GranteeProfile, unique_id=self.kwargs.get('unique_id'))
      

  def form_valid(self, form):
      messages.success(self.request, "Activity has been successfully updated.")
      return super(GranteeUpdateView, self).form_valid(form)

  def get_success_url(self):
      return reverse_lazy('view-grantee')  # Redirect after saving


#========================= Delete Grantee ======================================
class GranteeDeleteView(BSModalDeleteView):
  model = GranteeProfile
  template_name = 'grantees/delete_grantee.html'
  success_message = 'Delete was successfully deleted.'
  success_url = reverse_lazy('grantees')
  
  def get_object(self, queryset=None):
    return get_object_or_404(GranteeProfile, unique_id=self.kwargs.get('unique_id'))



#==============================================================================


#AFPCAA view==========================================================
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def afpcaa(request):
  form_class = AFPCAAListForm
  template = 'pages/afpcaa.html'
  context = {
    'form': form_class,
    'title' : 'AFPCAA',
    'uri' : 'afpcaa',
    'options': get_settings(),
    
  }
  return render(request, template, context)


class AFPCAAAjaxDatatableView(AjaxDatatableView):
  model = AFPCAA
  title = 'AFPCAA'
  
  initial_order = ["id", "asc"], 
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    # AjaxDatatableView.render_row_tools_column_def(),
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'afpcaa', 'visible': True, 'title': 'Full Name', 'className': 'text-center', },
    {'name': 'afpcaa_sex', 'visible': True, 'width': '250px' },
    {'name': 'afpcaa_dob', 'title': 'Date of Birth', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center'},
    {'name': 'afpcaa_cp_number', 'visible': True, 'width': '250px' },
    {'name': 'afpcaa_civil_status', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },
    
  ]
  

  def customize_row(self, row, obj):
    edit_url = reverse('update-afpcaa', kwargs={'unique_id': obj.unique_id})
    delete_url = reverse('delete-afpcaa', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
        f'<a href="{edit_url}" class="btn btn-xs btn-primary">'
        f'<i class="fas fa-pencil-alt"></i> Edit</a>&nbsp;'
        f'<button type="button" class="delete-data bs-modal btn btn-xs btn-danger" data-form-url="{delete_url}">'
        f'<i class="fas fa-trash"></i> Delete</button>&nbsp;'
    )
    return row

#========================= Create AFPCAA ======================================
class AFPCAACreateView(BSModalCreateView):
    template_name = 'pages/afpcaa/create_afpcaa.html'
    form_class = CreateAFPCAAForm
    success_message = 'AFPCAA was successfully created.'
    success_url = reverse_lazy('afpcaa')

    def get_context_data(self, **kwargs):
      ctx = super(AFPCAACreateView, self).get_context_data(**kwargs)
      ctx['segment'] = 'afpcaa'
      ctx['mode'] = 'Create'
      ctx['options'] = get_settings()
      return ctx


    def form_valid(self, form):   
      self.object = form.save()
      
      messages.success(self.request, "AFPCAA has been successfully created.")
      return super().form_valid(form)

      
    def get_success_url(self):
      return reverse_lazy('view-afpcaa')  # Redirect after saving

#========================= Update AFPCAA ======================================
class AFPCAAUpdateView(UpdateView):
  model = AFPCAA
  form_class = UpdateAFPCAAForm
  template_name = 'pages/afpcaa/update_afpcaa.html'
  success_url = reverse_lazy('afpcaa')

  def get_context_data(self, **kwargs):
    ctx = super(AFPCAAUpdateView, self).get_context_data(**kwargs)
    ctx['uri'] = 'update-afpcaa'
    ctx['options'] = get_settings()
    ctx['title'] = 'Update AFPCAA'
    
    return ctx

  def get_object(self, queryset=None):
    return get_object_or_404(AFPCAA, unique_id=self.kwargs.get('unique_id'))
      

  def form_valid(self, form):
      messages.success(self.request, "Activity has been successfully updated.")
      return super(AFPCAAUpdateView, self).form_valid(form)

  def get_success_url(self):
      return reverse_lazy('afpcaa')  # Redirect after saving




#========================= Delete Grantee ======================================
class AFPCAADeleteView(BSModalDeleteView):
  model = AFPCAA
  template_name = 'pages/afpcaa/delete_afpcaa.html'
  success_message = 'AFPCAA was successfully deleted.'
  success_url = reverse_lazy('afpcaa')
  
  def get_object(self, queryset=None):
    return get_object_or_404(AFPCAA, unique_id=self.kwargs.get('unique_id'))


#==============================================================================


#Guardian view==========================================================
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def guardian(request):
  form_class = GuardianListForm
  template = 'pages/guardians.html'
  context = {
    'form': form_class,
    'title' : 'Guardian',
    'uri' : 'guardian',
    'options': get_settings(),
    
  }
  return render(request, template, context)


class GuardianAjaxDatatableView(AjaxDatatableView):
  model = Guardian
  title = 'Guardian'
  
  initial_order = ["id", "asc"], 
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    # AjaxDatatableView.render_row_tools_column_def(),
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'guardian', 'visible': True, 'title': 'Full Name', 'className': 'text-center', },
    {'name': 'guardian_mailing_address', 'visible': True, 'width': '250px' },
    {'name': 'guardian_email', 'title': 'Email', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center'},
    {'name': 'guardian_phone_number', 'visible': True, 'width': '250px' },
    {'name': 'guardian_cp_number', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },
    
  ]
  

  def customize_row(self, row, obj):
    
  
    row['tools'] = (
    '<a href="update/%s/" class="btn btn-xs btn-primary" type="button" name="button">'
    '<i class="fas fa-pencil-alt"></i> Edit</a>&nbsp;'
    '<button type="button" class="delete-data bs-modal btn btn-xs btn-danger" data-form-url="delete-afpcaa/%s/"><i class="fas fa-trash"></i> Delete</button>&nbsp;'
    '<a href="view-participants/%s/" class="btn btn-xs btn-success" type="button" name="button">'
    '<i class="far fa-eye"></i> View</a>&nbsp;'
    ) % (obj.unique_id, obj.unique_id, obj.unique_id)
    
    return

#========================= Create Guardian======================================
class GuardianCreateView(BSModalCreateView):
    template_name = 'pages/guardians/create_guardian.html'
    form_class = CreateGuardianForm
    success_message = 'Guardian was successfully created.'
    success_url = reverse_lazy('guardian')
    

    def get_context_data(self, **kwargs):
      ctx = super(GuardianCreateView, self).get_context_data(**kwargs)
      ctx['segment'] = 'guardian'
      ctx['mode'] = 'Create'
      ctx['options'] = get_settings()
      return ctx


    def form_valid(self, form):   
      self.object = form.save()

      messages.success(self.request, "Guardian has been successfully created.")
      return super().form_valid(form)

      
    def get_success_url(self):
      return reverse_lazy('view-guardian')  # Redirect after saving

#========================= Update Guardian ======================================
class GuardianUpdateView(UpdateView):

  def get_context_data(self, **kwargs):
    ctx = super(GuardianUpdateView, self).get_context_data(**kwargs)
    ctx['uri'] = 'update-guardian'
    ctx['options'] = get_settings()
    ctx['title'] = 'Update Guardian'
    
    return ctx

  def get_object(self, queryset=None):
    return get_object_or_404(Guardian, unique_id=self.kwargs.get('unique_id'))
      

  def form_valid(self, form):
      messages.success(self.request, "Guardian has been successfully updated.")
      return super(GuardianUpdateView, self).form_valid(form)

  def get_success_url(self):
      return reverse_lazy('view-guardian')  # Redirect after saving




#========================= DeleteGuardian ======================================
class GuardianDeleteView(BSModalDeleteView):
  model = Guardian
  template_name = 'pages/guardians/delete_guardian.html'
  success_message = 'Guardian was successfully deleted.'
  success_url = reverse_lazy('guardian')
  
  def get_object(self, queryset=None):
    return get_object_or_404(Guardian, unique_id=self.kwargs.get('unique_id'))


class GranteeProfileForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)  # Extract the 'request' parameter
        super().__init__(*args, **kwargs)

    class Meta:
        model = GranteeProfile
        fields = '__all__'