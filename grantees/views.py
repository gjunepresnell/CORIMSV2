from django.shortcuts import render
from django.template.loader import render_to_string
from django.db.models import Q, Prefetch, Count
import os, base64
from django.conf import settings
from django.core.files.storage import default_storage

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
  BSModalDeleteView
)
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseRedirect
from django.urls import reverse_lazy
from datetime import datetime
from django.views.generic import ListView
from django.db.models import Q
from django.views.generic.edit import (
  CreateView, UpdateView
)
from django.forms import inlineformset_factory
from django.views.generic.edit import CreateView
from django.shortcuts import redirect
from django.db import transaction

from ph_geography.models import Municipality, Province, Barangay, Region
from application.models import Application

from django.urls import reverse

#used in xhtml2pdf
from xhtml2pdf import pisa
from io import BytesIO
import openpyxl
from openpyxl.styles import Font, Alignment


 # Office Management
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def grantee(request):
  form = GranteeListForm()
  template = 'pages/grantees/grantee.html'
  context = {
    'form': form,
    'segment' : 'Grantee',
    'title' : 'Grantee',
    'uri' : 'grantee',
    'options': get_settings(),
    
  }
  return render(request, template, context)


class GranteeAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantee'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'picture', 'title': 'Pic', 'searchable': False, 'orderable': False, 'visible': True, 'className': 'text-center', },
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'className': 'text-center', 'searchable': True},
    {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFPCAA', 'width': '250px' },
    {'name': 'sex', 'visible': True, 'width': '250px' },
    {'name': 'fulladdress','title': 'Full Address', 'searchable': True},
    {'name': 'cp_number', 'visible': True, 'width': '250px' },
    {'name': 'grantee_status', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },
    
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    grantee = self.request.GET.get('grantee', None)
    if grantee:
        queryset = queryset.filter(id=grantee)
    
    
    status = self.request.GET.get('grantee_status', None)
    if status:
        queryset = queryset.filter(grantee_status=status)


    return queryset

  
  def customize_row(self, row, obj):
    row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'
    row['fulladdress'] = f"{obj.house_number} {obj.street} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"
    # Display AFPCAA full name properly
    if obj.grantee_afpcaa:
        afpcaa = obj.grantee_afpcaa
        row['grantee_afpcaa'] = f"{afpcaa.afpcaa_rank} {afpcaa.afpcaa_first_name} {afpcaa.afpcaa_middle_name or ''} {afpcaa.afpcaa_last_name} {afpcaa.afpcaa_ext_name or ''} {afpcaa.afpcaa_bos}"
    else:
        row['grantee_afpcaa'] = "N/A"

    edit_url = reverse('update-grantee', kwargs={'unique_id': obj.unique_id})
    delete_url = reverse('delete-grantee', kwargs={'unique_id': obj.unique_id})
    view_url = reverse('view-grantee', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
        f'<div class="btn-group">'
        f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{edit_url}\'">'
        f'<i class="fas fa-pencil-alt"></i> Edit</button>'
        f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{view_url}\'">'
        f'<i class="far fa-eye"></i> View</button>'
        f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="{delete_url}">'
        f'<i class="fas fa-trash"></i> Delete</button>'
        f'</div>'
    )
    return row


  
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

    

    def form_valid(self, form):
      region_id = self.request.POST.get("region")
      province_id = self.request.POST.get("province")
      municipality_id = self.request.POST.get("municipality")
      barangay_id = self.request.POST.get("barangay")

      form.instance.region = Region.objects.get(pk=region_id)
      form.instance.province = Province.objects.get(pk=province_id)
      form.instance.municipality = Municipality.objects.get(pk=municipality_id)
      form.instance.barangay = Barangay.objects.get(pk=barangay_id)

      return super().form_valid(form)

      
    def get_success_url(self):
      return reverse_lazy('grantee')  # Redirect after saving



def granteerecords(request, unique_id):
    template = 'pages/grantees/view_grantee.html'
    granteeprofile = GranteeProfile.objects.get(unique_id=unique_id)
    context = {
        'title': 'Grantee Records',
        'uri': 'view_activity',
        'options': get_settings(),
        'granteeprofile': granteeprofile,  # ✅ Correct key for use in the template
    }
    return render(request, template, context)

class ApplicationListAjaxDatatableView(AjaxDatatableView):
    model = Application
    title = 'Grantees Application List'
    initial_order = [["id", "asc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'


    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'profile', 'visible': True, 'title': 'Full Name', 'className': 'text-center', 'searchable': True},
        {"name": "program", "title": "Program", "orderable": True, "searchable": True},
        {"name": "app_school", "title": "School", "orderable": True, "searchable": True},
        {"name": "date_applied", "title": "Date Applied", "orderable": True, "searchable": True},
        {"name": "schoolyr_applied", "title": "School Year Applied", "orderable": True, "searchable": True},
        {"name": "course", "title": "Course", "orderable": True, "searchable": True},
        {"name": "schoolyr_approved", "title": "School Year Approved", "orderable": True, "searchable": True},
        {"name": "status", "title": "Status", "orderable": True, "searchable": True},
    ]

    def get_initial_queryset(self, request=None):
        # queryset = self.model.objects.filter(granteeprofile__unique_id=self.kwargs.get('unique_id'))
        queryset = self.model.objects.filter(profile__unique_id=self.kwargs.get('unique_id'))
        return queryset

    

class GranteeUpdateView(BSModalUpdateView):
    model = GranteeProfile
    form_class = GranteeProfileForm
    template_name = 'pages/grantees/update_grantee.html'
    success_message = 'Grantee has been successfully updated.'
    success_url = reverse_lazy('grantee')


    def get_object(self, queryset=None):
      return get_object_or_404(GranteeProfile, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['segment'] = 'grantee'
        ctx['mode'] = 'Update'
        ctx['options'] = get_settings()
        return ctx


    def get_success_url(self):
        return reverse_lazy('grantee')  # Redirect after saving


class GranteeDeleteView(BSModalDeleteView):
  model = GranteeProfile
  template_name = 'layouts/form-data-delete.html'   
  success_message = 'Grantee was successfully deleted.'
  success_url = reverse_lazy('grantee')

  def get_object(self, queryset=None):
      return get_object_or_404(GranteeProfile, unique_id=self.kwargs.get('unique_id'))

  def get_context_data(self, **kwargs):
      ctx = super(GranteeDeleteView, self).get_context_data(**kwargs)
      ctx['segment'] = 'Grantee'
      ctx['mode'] = 'Delete'
      ctx['options'] = get_settings()
      ctx['object_name'] = self.object.firstname  # Or whatever field identifies the Guardian
      return ctx
  
  
#==============================================================================


def load_provinces(request):
    region_id = request.GET.get('region_id')
    provinces = Province.objects.filter(region_id=region_id).order_by('name')
    return HttpResponse('<option value="">Select province</option>' + ''.join(
        f'<option value="{prov.pk}">{prov.name}</option>' for prov in provinces))

def load_municipalities(request):
    province_id = request.GET.get('province_id')
    municipalities = Municipality.objects.filter(province_id=province_id).order_by('name')
    return HttpResponse('<option value="">Select municipality</option>' + ''.join(
        f'<option value="{mun.pk}">{mun.name}</option>' for mun in municipalities))

def load_barangays(request):
    municipality_id = request.GET.get('municipality_id')
    barangays = Barangay.objects.filter(municipality_id=municipality_id).order_by('name')
    return HttpResponse('<option value="">Select barangay</option>' + ''.join(
        f'<option value="{bgy.pk}">{bgy.name}</option>' for bgy in barangays))


#AFPCAA view==========================================================

@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def afpcaa(request):
  form_class = AFPCAAListForm
  template = 'pages/grantees/afpcaa.html'
  context = {
    'form': form_class,
    'segment' : 'AFPCAA',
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
  

  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    afpcaa = self.request.GET.get('afpcaa', None)
    if afpcaa:
        queryset = queryset.filter(id=afpcaa)
    
    
    return queryset

  def customize_row(self, row, obj):
    edit_url = reverse('update-afpcaa', kwargs={'unique_id': obj.unique_id})
    delete_url = reverse('delete-afpcaa', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
        f'<div class="btn-group">'
        f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{edit_url}\'">'
        f'<i class="fas fa-pencil-alt"></i> Edit</button>'
        f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="{delete_url}">'
        f'<i class="fas fa-trash"></i> Delete</button>'
        f'</div>'
    )
    return row


#========================= Create AFPCAA ======================================

DependentFormSet = inlineformset_factory(
    AFPCAA,
    Dependent,
    form=DependentForm,
    fields=['full_name', 'dob', 'year_level', 'educ_program'],
    extra=1,
    fk_name='afpcaa_member'  # or the correct field name
)


class AFPCAACreateView(BSModalCreateView):
    template_name = 'pages/grantees/create_afpcaa.html'
    form_class = CreateAFPCAAForm
    success_message = 'AFPCAA was successfully created.'
    success_url = reverse_lazy('afpcaa')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['dependent_formset'] = DependentFormSet(self.request.POST, prefix='dependent_afpcaa')
        else:
            ctx['dependent_formset'] = DependentFormSet(prefix='dependent_afpcaa')

        ctx['segment'] = 'afpcaa'
        ctx['mode'] = 'Create'
        ctx['options'] = get_settings()
        return ctx

    def form_valid(self, form):
        context = self.get_context_data()
        dependent_formset = context['dependent_formset']

        if form.is_valid() and dependent_formset.is_valid():
            with transaction.atomic():
                self.object = form.save()  # ✅ Save AFPCAA instance first
                dependent_formset.instance = self.object  # ✅ Assign instance after saving parent
                dependent_formset.save()  # ✅ Now safe to save dependents
            return super().form_valid(form)

        return self.form_invalid(form)
        
#========================= Update AFPCAA ======================================
class AFPCAAUpdateView(BSModalUpdateView):

  model = AFPCAA
  form_class = CreateAFPCAAForm
  template_name = 'pages/grantees/update_afpcaa.html'
  success_message = 'AFPCAA has been successfully updated.'
  success_url = reverse_lazy('afpcaa')
  

  def get_object(self, queryset=None):
        return get_object_or_404(AFPCAA, unique_id=self.kwargs.get('unique_id'))

  def get_context_data(self, **kwargs):
    ctx = super().get_context_data(**kwargs)
    
    # Ensure self.object is available
    if not hasattr(self, 'object'):
        self.object = self.get_object()

    if self.request.POST:
        ctx['dependent_formset'] = DependentFormSet(
            self.request.POST,
            self.request.FILES,
            instance=self.object,
            prefix='dependent_afpcaa'
        )
    else:
        ctx['dependent_formset'] = DependentFormSet(
            instance=self.object,
            prefix='dependent_afpcaa'
        )

    ctx['segment'] = 'AFPCAA'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx

  def form_valid(self, form):
    context = self.get_context_data()
    dependent_formset = context['dependent_formset']

    if dependent_formset.is_valid():
        with transaction.atomic():
            self.object = form.save()
            dependents = dependent_formset.save(commit=False)

            for dependent in dependents:
                dependent.afpcaa_member = self.object
                dependent.updated_by = self.request.user
                dependent.save()

            for obj in dependent_formset.deleted_objects:
                obj.delete()

            dependent_formset.save_m2m()

        return super().form_valid(form)

    return self.form_invalid(form)

def get_success_url(self):
    return reverse_lazy('afpcaa')  # Redirect after saving 
  
  
  
  

#========================= Delete Grantee ======================================

class AFPCAADeleteView(BSModalDeleteView):
    model = AFPCAA
    template_name = 'layouts/form-data-delete.html'  
    success_message = 'AFPCAA was successfully deleted.'
    success_url = reverse_lazy('afpcaa')

    def get_object(self, queryset=None):
        return get_object_or_404(AFPCAA, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super(AFPCAADeleteView, self).get_context_data(**kwargs)
        ctx['segment'] = 'AFPCAA'
        ctx['mode'] = 'Delete'
        ctx['options'] = get_settings()
        ctx['object_name'] = self.object.afpcaa  # Or whatever field identifies the Guardian
        return ctx

#==============================================================================


#Guardian view==========================================================
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def guardian(request):
  form_class = GuardianListForm
  template = 'pages/grantees/guardian.html'
  context = {
    'form': form_class,
    'segment' : 'Guardian',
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
  
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    guardian = self.request.GET.get('guardian', None)
    if guardian:
        queryset = queryset.filter(id=guardian)
    
    
    return queryset
  def customize_row(self, row, obj):
    edit_url = reverse('update-guardian', kwargs={'unique_id': obj.unique_id})
    delete_url = reverse('delete-guardian', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
        f'<div class="btn-group">'
        f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="{edit_url}">'
        f'<i class="fas fa-pencil-alt"></i> Edit</button>'
        f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="{delete_url}">'
        f'<i class="fas fa-trash"></i> Delete</button>'
        f'</div>'
    )
    return row
  


#========================= Create Guardian======================================

    
class GuardianCreateView(BSModalCreateView):
  template_name = 'layouts/form-data.html'
  form_class = CreateGuardianForm
  success_message = 'Guardian was successfully created.'
  success_url = reverse_lazy('guardian')
  
  def get_context_data(self, **kwargs):
    ctx = super(GuardianCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'guardian'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
    

    

#========================= Update Guardian ======================================


class GuardianUpdateView(BSModalUpdateView):
    model = Guardian
    form_class = CreateGuardianForm
    template_name = 'layouts/form-data.html'
    success_message = 'Guardian has been successfully updated.'
    success_url = reverse_lazy('guardian')

    def get_object(self, queryset=None):
        return get_object_or_404(Guardian, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['segment'] = 'Guardian'
        ctx['mode'] = 'Update'
        ctx['options'] = get_settings()
        return ctx


#========================= DeleteGuardian ======================================


class GuardianDeleteView(BSModalDeleteView):
    model = Guardian
    template_name = 'layouts/form-data-delete.html' 
    success_message = 'Guardian was successfully deleted.'
    success_url = reverse_lazy('guardian')

    def get_object(self, queryset=None):
        return get_object_or_404(Guardian, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super(GuardianDeleteView, self).get_context_data(**kwargs)
        ctx['segment'] = 'Guardian'
        ctx['mode'] = 'Delete'
        ctx['options'] = get_settings()
        ctx['object_name'] = self.object.guardian  # Or whatever field identifies the Guardian
        return ctx


#================================Printout Grantee Profile=========================
@login_required(login_url='login')
def generate_pdf_grantee_profile(request, unique_id):
    # Get GranteeProfile
    try:
        grantee = GranteeProfile.objects.get(unique_id=unique_id)
    except GranteeProfile.DoesNotExist:
        return HttpResponse('Grantee not found', status=404)

    # Get related Application
    application = Application.objects.filter(profile=grantee).order_by('-date_applied')
    

    # Handle profile picture
    if grantee.picture and grantee.picture.path:
        try:
            with open(grantee.picture.path, "rb") as image_file:
                picture_base64 = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception:
            picture_base64 = ""
    else:
        picture_base64 = ""

    # Logos
    image_path_ebso = os.path.join(settings.BASE_DIR, "static/assets/images", "logo_report_ebso.png")
    image_path_afp = os.path.join(settings.BASE_DIR, "static/assets/images", "logo_report_afp.png")

    try:
        with open(image_path_ebso, "rb") as image_file:
            image_ima_base64 = base64.b64encode(image_file.read()).decode('utf-8')
    except FileNotFoundError:
        image_ima_base64 = ""

    try:
        with open(image_path_afp, "rb") as image_file:
            image_afp_base64 = base64.b64encode(image_file.read()).decode('utf-8')
    except FileNotFoundError:
        image_afp_base64 = ""

    image_data = None
    if grantee.picture:
        try:
            with grantee.picture.open('rb') as image_file:
                image_data = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            image_data = None

    # Build context
    context = {
        'grantee': grantee,
        'application': application,
        'picture_base64': picture_base64,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'grantee_photo_base64': image_data,
    }

    # Render template to HTML
    html_content = render_to_string('pages/grantees/grantee_profile_report.html', context)

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="GranteeProfile_{grantee.fullname}.pdf"'

    pisa_status = pisa.CreatePDF(html_content, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response

