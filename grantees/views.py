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

from ph_geography.models import Municipality, Province, Barangay, Region # type: ignore
from application.models import Application

import pandas as pd # type: ignore
from datetime import datetime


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
    {'name': 'fullname', 'visible': True, 'title': 'Full Name','max_length': 50, 'searchable': True},
    {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFP/CAA','max_length': 50, 'width': '250px' },
    {'name': 'sex', 'visible': True, 'width': '250px' },
    {'name': 'fulladdress','title': 'Full Address','max_length': 50, 'searchable': True},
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
    afpcaa = self.request.GET.get('grantee_afpcaa', None)
    if afpcaa:
        queryset = queryset.filter(grantee_afpcaa=afpcaa)


    return queryset

  
  def customize_row(self, row, obj):
    user = self.request.user
    user_role = getattr(getattr(user, 'profile', None), 'role', None)
    user_role_name = getattr(user_role, 'role', None)

    row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'
    row['fulladdress'] = f"{obj.house_number} {obj.street} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"
    # Display AFPCAA full name properly
    if obj.grantee_afpcaa:
        afpcaa = obj.grantee_afpcaa
        row['grantee_afpcaa'] = str(afpcaa)
    else:
        row['grantee_afpcaa'] = "N/A"

    edit_url = reverse('update-grantee', kwargs={'unique_id': obj.unique_id})
    delete_url = reverse('delete-grantee', kwargs={'unique_id': obj.unique_id})
    view_url = reverse('view-grantee', kwargs={'unique_id': obj.unique_id})
    stipend_url = reverse('view-grantee-stipends-data', kwargs={'grantee_uuid': obj.unique_id})
    tuition_url = reverse('view-grantee-tuition-data', kwargs={'grantee_uuid': obj.unique_id})

    if user_role_name == 'CSS' or user_role_name == 'Super Administrator' or user_role_name == 'Admin':
        # Show Edit and Delete for CSS users
        delete_option = ""
        if str(obj.grantee_status) == "Inactive":
            delete_option = (
                f'<li><a href="#" type="button" class="dropdown-item bs-modal text-danger delete-data" data-form-url="{delete_url}">'
                f'<i class="fas fa-trash"></i> Delete</a></li>'
            )
        
        row['tools'] = (
            f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" onclick="window.location.href=\'{edit_url}\'"><i class="fas fa-eye"></i> Edit</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal update-data" onclick="window.location.href=\'{view_url}\'"><i class="fas fa-edit"></i> View</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal delete-data" data-form-url="{stipend_url}"><i class="fas fa-credit-card"></i> Stipends</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal delete-data" data-form-url="{tuition_url}"><i class="fas fa-money-check"></i> Tuitions</a></li>'
            f'{delete_option}'
            f'</ul></div>'
        )
    else:
        # Show only View for other users
        row['tools'] = (
            f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal update-data" onclick="window.location.href=\'{view_url}\'"><i class="fas fa-edit"></i> View</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal delete-data" data-form-url="{stipend_url}"><i class="fas fa-credit-card"></i> Stipends</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal delete-data" data-form-url="{tuition_url}"><i class="fas fa-money-check"></i> Tuitions</a></li>'
            f'</ul></div>'
        )

    
    return row


  
class GranteeCreateView(BSModalCreateView):
  
    template_name = 'pages/grantees/create_grantee.html'
    form_class = GranteeProfileForm
    success_message = 'Grantee was successfully created.'
    
    success_url = reverse_lazy('grantee')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['afpcaa_form'] = CreateAFPCAAForm(self.request.POST)
            ctx['guardian_form'] = CreateGuardianForm(self.request.POST)
            ctx['dependent_formset'] = DependentFormSet(self.request.POST, prefix='dependent_afpcaa')
        else:
            ctx['afpcaa_form'] = CreateAFPCAAForm()
            ctx['guardian_form'] = CreateGuardianForm()
            ctx['dependent_formset'] = DependentFormSet(prefix='dependent_afpcaa')
        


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

        # Set updated_by before saving
        if self.request.user.is_authenticated:
            form.instance.updated_by = self.request.user

        context = self.get_context_data()
        afpcaa_form = context['afpcaa_form']
        guardian_form = context['guardian_form']
        dependent_formset = context['dependent_formset']

        if afpcaa_form.is_valid() and guardian_form.is_valid() and dependent_formset.is_valid():
            # --- AFPCAA duplicate check ---
            afpcaa_data = afpcaa_form.cleaned_data
            afpcaa_obj = AFPCAA.objects.filter(
                afpcaa_first_name=afpcaa_data['afpcaa_first_name'],
                afpcaa_last_name=afpcaa_data['afpcaa_last_name'],
                afpcaa_middle_name=afpcaa_data.get('afpcaa_middle_name')
            ).first()
            if not afpcaa_obj:
                afpcaa = afpcaa_form.save(commit=False)
                # grantee_profile will be set below
            else:
                afpcaa = afpcaa_obj

            # --- Guardian duplicate check ---
            guardian_data = guardian_form.cleaned_data
            guardian_obj = Guardian.objects.filter(
                guardian_first_name=guardian_data['guardian_first_name'],
                guardian_last_name=guardian_data['guardian_last_name'],
                guardian_middle_name=guardian_data.get('guardian_middle_name')
            ).first()
            if not guardian_obj:
                guardian = guardian_form.save(commit=False)
            else:
                guardian = guardian_obj

            # Save GranteeProfile (so it has a PK)
            grantee = form.save(commit=False)
            grantee.save()

            # Save AFPCAA if new, and set relation
            if not afpcaa.pk:
                afpcaa.grantee_profile = grantee
                afpcaa.save()
            # Save Guardian if new
            if not guardian.pk:
                guardian.save()

            # Assign to GranteeProfile and save again
            grantee.grantee_afpcaa = afpcaa
            grantee.grantee_guardian = guardian
            grantee.save()

            # Now save the dependent formset
            with transaction.atomic():
                self.object = grantee  # for consistency
                dependent_formset.instance = afpcaa  # <-- set to AFPCAA instance
                dependent_formset.save()

            # Optionally: create GranteeStatusLogs here
            GranteeStatusLogs.objects.create(
                grantee=grantee,
                grantee_status=grantee.grantee_status,
                updated_by=self.request.user if self.request.user.is_authenticated else None,
                remarks="Newly Created Grantee"
            )

            messages.success(self.request, "Grantee added successfully!")  # <-- Success message
            return super().form_valid(form)
        else:
            return self.form_invalid(form)

      
def get_success_url(self):
    return reverse_lazy('grantee')  # Redirect after saving



def granteerecords(request, unique_id):
    template = 'pages/grantees/view_grantee.html'
    granteeprofile = GranteeProfile.objects.get(unique_id=unique_id)
    context = {
        'title': 'Grantee Records',
        'uri': 'view_grantee',
        'options': get_settings(),
        'granteeprofile': granteeprofile,  # ✅ Correct key for use in the template
        'grantee_status_list': GranteeStatus.objects.all(),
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
    

def granteehistory(request, unique_id):
    template = 'pages/grantees/grantee_history.html'
    granteeprofile = GranteeProfile.objects.get(unique_id=unique_id)
    context = {
        'title': 'Grantee Status History',
        'uri': 'view-grantee-history',
        'options': get_settings(),
        'granteeprofile': granteeprofile,  # ✅ Correct key for use in the template
    }
    return render(request, template, context)

class StatusHistoryListAjaxDatatableView(AjaxDatatableView):
    model = GranteeStatusLogs
    title = 'Grantee Status History List'
    initial_order = [["id", "asc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'


    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'updated_by', 'visible': True, 'title': 'User Name', 'className': 'text-center', 'searchable': True},
        {"name": "updated_at", "title": "Date Updated", "orderable": True, "searchable": True},
        {"name": "grantee_status", "title": "Grantee Status", "orderable": True, "searchable": True},
        {"name": "remarks", "title": "Remarks", "orderable": True, "searchable": True},
    ]

    def get_initial_queryset(self, request=None):
        queryset = super().get_initial_queryset(request)
        grantee_id = self.kwargs.get('unique_id') or self.request.GET.get('grantee_id')
        if grantee_id:
            queryset = queryset.filter(grantee__unique_id=grantee_id)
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
        grantee = self.object

        # Pass AFPCAA and Guardian forms with instance if they exist
        if self.request.POST:
            afpcaa_instance = grantee.grantee_afpcaa
            ctx['afpcaa_form'] = CreateAFPCAAForm(self.request.POST, instance=afpcaa_instance)
            ctx['guardian_form'] = CreateGuardianForm(self.request.POST, instance=grantee.grantee_guardian)
            ctx['dependent_formset'] = DependentFormSet(
                self.request.POST,
                self.request.FILES,
                instance=afpcaa_instance,
                prefix='dependent_afpcaa'
            )
        else:
            afpcaa_instance = grantee.grantee_afpcaa
            ctx['afpcaa_form'] = CreateAFPCAAForm(instance=afpcaa_instance)
            ctx['guardian_form'] = CreateGuardianForm(instance=grantee.grantee_guardian)
            ctx['dependent_formset'] = DependentFormSet(
                instance=afpcaa_instance,
                prefix='dependent_afpcaa'
            )

        ctx['segment'] = 'grantee'
        ctx['mode'] = 'Update'
        ctx['options'] = get_settings()
        return ctx

    def form_valid(self, form):
        context = self.get_context_data()
        afpcaa_form = context['afpcaa_form']
        guardian_form = context['guardian_form']
        dependent_formset = context['dependent_formset']

        if self.request.user.is_authenticated:
            form.instance.updated_by = self.request.user

        grantee = form.save(commit=False)
        old_status = grantee.grantee_status_id

        if afpcaa_form.is_valid() and guardian_form.is_valid() and dependent_formset.is_valid():
            with transaction.atomic():
                afpcaa = afpcaa_form.save()
                guardian = guardian_form.save()

                grantee.grantee_afpcaa = afpcaa
                grantee.grantee_guardian = guardian
                grantee.save()

                # Now check for status change and log it
                if old_status != grantee.grantee_status_id:
                    GranteeStatusLogs.objects.create(
                        grantee=grantee,
                        grantee_status=grantee.grantee_status,  # <-- Use the FK object, not cleaned_data
                        updated_by=self.request.user,
                        remarks="Status changed"
                    )

                dependents = dependent_formset.save(commit=False)
                for dependent in dependents:
                    dependent.afpcaa_member = afpcaa
                    dependent.updated_by = self.request.user
                    dependent.save()

                for obj in dependent_formset.deleted_objects:
                    obj.delete()

                dependent_formset.save_m2m()

            return super().form_valid(form)
        else:
            return self.form_invalid(form)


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
        ctx = super().get_context_data(**kwargs)
        ctx['segment'] = 'Grantee'
        ctx['mode'] = 'Delete'
        ctx['options'] = get_settings()
        ctx['object_name'] = self.object.firstname
        return ctx

    def form_valid(self, form):
        self.object = self.get_object()

        # Prevent deletion if related application exists
        if Application.objects.filter(profile=self.object).exists():
            messages.error(self.request, 'Cannot delete this grantee because there are related application records.')
            return HttpResponseRedirect(self.success_url)

        # Manually delete dependents → AFPCAA → Guardian
        if self.object.grantee_afpcaa:
            self.object.grantee_afpcaa.dependent_afpcaa.all().delete()
            self.object.grantee_afpcaa.delete()

        if self.object.grantee_guardian:
            self.object.grantee_guardian.delete()

        return super().form_valid(form)
  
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

        # Set updated_by before saving
        if self.request.user.is_authenticated:
            form.instance.updated_by = self.request.user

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

    # Set updated_by before saving
    if self.request.user.is_authenticated:
        form.instance.updated_by = self.request.user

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

# ---------------Approval of Grantee Status----------------
@login_required(login_url='login')
def change_grantee_status(request, unique_id):
    grantee = get_object_or_404(GranteeProfile, unique_id=unique_id)
    if request.method == "POST":
        status_id = request.POST.get("grantee_status")
        if status_id:
            from .models import GranteeStatus, GranteeStatusLogs
            new_status = GranteeStatus.objects.get(pk=status_id)
            if grantee.grantee_status != new_status:
                grantee.grantee_status = new_status
                grantee.save()
                # Log the change
                GranteeStatusLogs.objects.create(
                    grantee=grantee,
                    grantee_status=new_status,
                    updated_by=request.user if request.user.is_authenticated else None,
                    remarks="Changed via profile view"
                )
                messages.success(request, "Grantee status updated.")
    return redirect('view-grantee', unique_id=unique_id)   

#-------------------------------------------------------------------------



#===========================UPLOAD=========================================
import traceback
from django.core.management.base import BaseCommand

@login_required(login_url='login')
def upload_grantees(request):
    if request.method == "POST":
        form = GranteeExcelUploadForm(request.POST, request.FILES)
        if form.is_valid():
            excel_file = request.FILES["excel_file"]

            try:
                with transaction.atomic():
                    df_grantee = pd.read_excel(excel_file, sheet_name="GranteeProfile")
                    df_afpcaa = pd.read_excel(excel_file, sheet_name="AFPCAA")
                    df_guardian = pd.read_excel(excel_file, sheet_name="GUARDIAN")
                    df_dependent = pd.read_excel(excel_file, sheet_name="DEPENDENTS")

                    # --- Upload AFPCAA ---
                    afpcaa_map = {}
                    for _, row in df_afpcaa.iterrows():
                        key = (str(row["Grantee Last Name *"]).strip().lower(),
                               str(row["Grantee First Name *"]).strip().lower(),
                               str(row["Grantee Middle Name"] or "").strip().lower())

                        bos_obj = None
                        bos_value = str(row.get("Branch of Service *") or "").strip()
                        if bos_value:
                            bos_obj = BOS.objects.filter(bos__iexact=bos_value).first()
                            if not bos_obj:
                                raise ValueError(f"Branch of Service '{bos_value}' not found in BOS table.")
                            
                        afpcaaclass_obj = None
                        afpcaaclass_value = str(row.get("Classification*") or "").strip()
                        if afpcaaclass_value:
                            afpcaaclass_obj = AFPCAAClassification.objects.filter(afpcaa_classification__iexact=afpcaaclass_value).first()
                            if not afpcaaclass_obj:
                                raise ValueError(f"AFPCAA Classification '{afpcaaclass_value}' not found in AFPCAA Classification table.")
                        
                        milstatus_obj = None
                        milstatus_value = str(row.get("Military Status *") or "").strip()
                        if milstatus_value:
                            milstatus_obj = MilStatus.objects.filter(mil_status__iexact=milstatus_value).first()
                            if not milstatus_obj:
                                raise ValueError(f"AFPCAA Military Status '{milstatus_value}' not found in AFPCAA MilStatus table.")
                            
                        office_obj = None
                        office_value = str(row.get("Office *") or "").strip()
                        if office_value:
                            office_obj = Office.objects.filter(office__iexact=office_value).first()
                            if not office_obj:
                                raise ValueError(f"AFPCAA Office '{office_value}' not found in AFPCAA Office table.")
                            
                        rank_obj = None
                        rank_value = str(row.get("Rank *") or "").strip()
                        if rank_value:
                            rank_obj = Rank.objects.filter(rank__iexact=rank_value).first()
                            if not rank_obj:
                                raise ValueError(f"AFPCAA Rank '{rank_value}' not found in AFPCAA Rank table.")

                        afpcaa = AFPCAA.objects.create(
                            afpcaa_first_name=row["AFP/CAA First Name *"],
                            afpcaa_last_name=row["AFP/CAA Last Name *"],
                            afpcaa_middle_name=row.get("AFP/CAA Middle Name"),
                            afpcaa_ext_name=row.get("AFP/CAA EXT NAME"),
                            afpsn=row.get("SERIAL NUMBER"),
                            afpcaa_email=row.get("Email"),
                            afpcaa_cp_number=row.get("MOBILE NUMBER"),
                            afpcaa_phone_number=row.get("PHONE NUMBER"),
                            afpcaa_dod=row.get("DATE OF DEATH"),
                            afpcaa_dob=row.get("Date of Birth*"),
                            afpcaa_pob=row.get("BIRTH PLACE*"),
                            afpcaa_civil_status=row.get("Civil Status*"),
                            afpcaa_sex=row.get("Sex*"),
                            afpcaa_bos=bos_obj, 
                            afpcaa_classification=afpcaaclass_obj,
                            afpcaa_mil_status = milstatus_obj,
                            afpcaa_office = office_obj,
                            afpcaa_rank = rank_obj,
                            updated_by=request.user,
                            is_solo=True if str(row.get("IS SOLO PARENT *")).strip().lower() in ["yes", "true", "1"] else False
                        )
                        afpcaa_map[key] = afpcaa.id

                    # --- Upload Guardian ---
                    guardian_map = {}
                    for _, row in df_guardian.iterrows():
                        key = (str(row["Grantee Last Name *"]).strip().lower(),
                               str(row["Grantee First Name *"]).strip().lower(),
                               str(row["Grantee Middle Name"] or "").strip().lower())
                    

                        guardian = Guardian.objects.create(
                            guardian_first_name=row["GUARDIAN FIRST NAME *"],
                            guardian_last_name=row["GUARDIAN LAST NAME *"],
                            guardian_middle_name=row.get("GUARDIAN MIDDLE NAME"),
                            guardian_ext_name=row.get("GUARDIAN EXT NAME"),
                            guardian_email=row.get("EMAIL*"),
                            guardian_cp_number=row.get("MOBILE NUMBER*"),
                            guardian_phone_number=row.get("PHONE NUMBER"),
                            guardian_mailing_address=row.get("MAILING ADDRESS*"),
                            guardian_provincial_address=row.get("PROVINCIAL ADDRESS*"),
                            updated_by=request.user,
                            
                        )
                        guardian_map[key] = guardian.id

                    # --- Upload Dependent ---
                    dependent_map = {}
                    for _, row in df_dependent.iterrows():
                        key = (str(row["Grantee Last Name *"]).strip().lower(),
                               str(row["Grantee First Name *"]).strip().lower(),
                               str(row["Grantee Middle Name"] or "").strip().lower())
                    
                        afpcaa_id = afpcaa_map.get(key)

                        program_obj = None
                        program_value = str(row.get("Program") or "").strip()
                        if program_value:
                            program_obj = Program.objects.filter(program_name__iexact=program_value).first()
                            if not program_obj:
                                raise ValueError(f"Program '{program_value}' not found in Program table.")
                            
                        dependent = Dependent.objects.create(
                            full_name=row["DEPENDENTS FULL NAME*"],
                            dob=row["Date of Birth*"],
                            year_level=row.get("Year Level"),
                            educ_program=program_obj,
                            updated_by=request.user,
                            afpcaa_member_id=afpcaa_id,
                        )
                        dependent_map[key] = dependent.id

                    # --- Upload GranteeProfile ---
                    for _, row in df_grantee.iterrows():
                        key = (str(row["Last Name *"]).strip().lower(),
                               str(row["First Name *"]).strip().lower(),
                               str(row["Middle Name"] or "").strip().lower())
                        
                        bos_obj = None
                        bos_value = str(row.get("Branch of Service *") or "").strip()
                        if bos_value:
                            bos_obj = BOS.objects.filter(bos__iexact=bos_value).first()
                            if not bos_obj:
                                raise ValueError(f"Branch of Service '{bos_value}' not found in BOS table.")
                        
                        granteestatus_obj = None
                        granteestatus_value = str(row.get("Grantee Status*") or "").strip()
                        if granteestatus_value:
                            granteestatus_obj = GranteeStatus.objects.filter(grantee_status__iexact=granteestatus_value).first()
                            if not granteestatus_obj:
                                raise ValueError(f"Grantee Status '{granteestatus_value}' not found in BOS table.")

                        office_obj = None
                        office_value = str(row.get("Office") or "").strip()
                        if office_value:
                            office_obj = Office.objects.filter(office__iexact=office_value).first()
                            if not office_obj:
                                raise ValueError(f"Office '{office_value}' not found in Office table.")
                            
                        rank_obj = None
                        rank_value = str(row.get("Rank") or "").strip()
                        if rank_value:
                            rank_obj = Rank.objects.filter(rank__iexact=rank_value).first()
                            if not rank_obj:
                                raise ValueError(f"Rank '{rank_value}' not found in Rank table.")
                            
                        region_obj = None
                        region_value = str(row.get("Region *") or "").strip()
                        if region_value:
                            region_obj = Region.objects.filter(name__iexact=region_value).first()
                            if not region_obj:
                                raise ValueError(f"Region '{region_value}' not found in Region table.")
                            
                        province_obj = None
                        province_value = str(row.get("Province *") or "").strip()
                        if province_value:
                            province_obj = Province.objects.filter(name__iexact=province_value).first()
                            if not province_obj:
                                raise ValueError(f"Province '{province_value}' not found in Province table.")

                        municipal_obj = None
                        municipal_value = str(row.get("Municipality *") or "").strip()
                        if municipal_value:
                            municipal_obj = Municipality.objects.filter(name__iexact=municipal_value).first()
                            if not municipal_obj:
                                raise ValueError(f"Municipality '{municipal_value}' not found in Municipality table.")
                        
                        barangay_obj = None
                        barangay_value = str(row.get("Barangay *") or "").strip()
                        if barangay_value:
                            barangay_obj = Barangay.objects.filter(name__iexact=barangay_value).first()
                            if not barangay_obj:
                                raise ValueError(f"Barangay '{barangay_value}' not found in Barangay table.")

                        grantee_afpcaa_id = afpcaa_map.get(key)
                        grantee_guardian_id = guardian_map.get(key)

                        GranteeProfile.objects.create(
                            lastname=row["Last Name *"],
                            firstname=row["First Name *"],
                            middle_name=row.get("Middle Name"),
                            ext_name=row.get("Ext Name"),
                            afpcaa_relationship=row.get("AFP/CAA Relationship*"),
                            grantee_email=row.get("Email*"),
                            cp_number=row.get("Mobile Number*"),
                            dob=row.get("Date of Birth *"),
                            pob=row.get("Place of Birth*"),
                            religion=row.get("Religion"),
                            civil_status=row.get("Civil Status*"),
                            sex=row.get("Sex*"),
                            street=row.get("Street"),
                            house_number=row.get("House Number"),
                            zip_code=row.get("ZIP Code"),
                            mailing_address=row.get("Mailing Address*"),
                            provincial_address=row.get("Provincial Address"),
                            phone_number=row.get("Telephone No"),
                            grantee_status=granteestatus_obj,
                            region=region_obj,
                            province=province_obj,
                            municipality=municipal_obj,
                            barangay=barangay_obj,
                            bos=bos_obj, 
                            office = office_obj,
                            rank = rank_obj,
                            updated_by=request.user,
                            grantee_afpcaa_id=grantee_afpcaa_id,
                            grantee_guardian_id=grantee_guardian_id,
                            
                        )

                messages.success(request, "✅ Excel file uploaded successfully!")
                return redirect("upload_grantees")

            except Exception as e:
                messages.error(request, f"❌ Error: {e}")
    else:
        form = GranteeExcelUploadForm()

    context = {
        "form": form,
        "options": get_settings(),
    }

    return render(request, "upload_grantees.html", context)