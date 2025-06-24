from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from xhtml2pdf import pisa
from .models import *
from .forms import *
from django import forms
import base64
import os
from django.conf import settings
from django.views.decorators.http import require_POST
from application.models import ApplicationRecord, GranteeProfile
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

from ph_geography.models import PhilippineGeography
from ph_geography.models import Municipality, Province, Barangay, Region
from .models import *
from .forms import *
from home.models import *
from home.functions import *
from home.decorators import *
from grantees.models import *
from django.urls import reverse
from django.http import HttpResponseForbidden

from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin

from django.utils.timezone import now
from .utils import get_changes
from django.db import transaction
from .models import *
from django.views.generic.edit import UpdateView 



@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def application(request):
    form = ApplicationFilterForm(request.GET or None)  
    application_form = ApplicationForm(request.POST or None)  

    if application_form.is_valid():
       
        application_form.save()
        messages.success(request, "Application created successfully.")

    template = 'pages/application/application_list.html'
    context = {
        'form': form,  
        'application_form': application_form, 
        'segment': 'Application',
        'title': 'Application',
        'uri': 'application',
        'options': get_settings(),
    }
    return render(request, template, context)

def viewApplicationRecord(request, unique_id): 
    template = 'pages/application/view_application.html'

    application = get_object_or_404(Application, unique_id=unique_id)
    profile = application.profile
    afpcaa = profile.grantee_afpcaa if profile else None
    guardian = profile.grantee_guardian if profile else None
    dependents = afpcaa.dependent_afpcaa.all() if afpcaa else None
    attachments = application.attachment_engagement.all()
    success_message = 'Application Status successfully updated.'

    is_epa = hasattr(request.user, 'profile') and request.user.profile.role.role == 'EPA'

    if request.method == 'POST' and is_epa:
        # print("POST received")
        # print("POST received in viewApplicationRecord")
        # print(f"POST data: {request.POST}")
        # print(f"User: {request.user} (Authenticated? {request.user.is_authenticated})")
        new_status_id = request.POST.get('status')
        print(f"New status ID: {new_status_id}")

        if new_status_id:
            try:
                new_status = AppStatus.objects.get(id=new_status_id)
                print(f"New status: {new_status}")

                if application.status != new_status:
                    old_status_name = application.status.status_name if application.status else "None"
                    new_status_name = new_status.status_name

                    application.status = new_status
                    application.save()
                    application.refresh_from_db()

                    print("Attempting to create ApplicationLog...")
                    try:
                        log = ApplicationLog.objects.create(
                            application=application,
                            user=request.user,
                            action='status changed',
                            note=f'Status changed from "{old_status_name}" to "{new_status_name}"'
                        )
                        print(f"ApplicationLog created with ID: {log.id}")
                    except Exception as e:
                        print(f"Error creating ApplicationLog: {e}")

                else:
                    print("Status unchanged, no log created.")

            except AppStatus.DoesNotExist:
                print("Invalid status selected.")



    status_choices = AppStatus.objects.all() if is_epa else None

    def encode_image_base64(image_path):
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode("utf-8")
        except FileNotFoundError:
            return None

    image_path_ebso = os.path.join(settings.BASE_DIR, "static/assets/images", "logo_report_ebso.png")
    image_path_afp = os.path.join(settings.BASE_DIR, "static/assets/images", "logo_report_afp.png")

    context = {
        'title': 'Application Record',
        'uri': 'view_application',
        'options': get_settings(),
        'profile': profile,
        'application': application,
        'attachments': attachments,
        'afpcaa': afpcaa,
        'guardian': guardian,
        'dependents': dependents,
        'image_ebso_base64': encode_image_base64(image_path_ebso),
        'image_afp_base64': encode_image_base64(image_path_afp),
        'is_epa': is_epa,
        'status_choices': status_choices,
    }

    return render(request, template, context)

@login_required
@require_POST
def update_application_status(request, unique_id):
    application = get_object_or_404(Application, unique_id=unique_id)

    if not (hasattr(request.user, 'profile') and request.user.profile.role.role == 'EPA'):
        return HttpResponseForbidden("You are not authorized to update status.")

    if request.method == 'POST':
        status_id = request.POST.get("status")
        remarks = request.POST.get("remarks", "").strip()  # get remarks

        if status_id:
            try:
                new_status = AppStatus.objects.get(id=status_id)

                if application.status != new_status:
                    old_status_name = application.status.app_status if application.status else "None"
                    new_status_name = new_status.app_status

                    application.status = new_status
                    application.save()

                    if new_status.id == 2:  # ID 2 = Approved
                        try:
                            new_grantee_status = GranteeStatus.objects.get(grantee_status__iexact="New Grantee")
                            application.profile.grantee_status = new_grantee_status
                            application.profile.save()
                        except GranteeStatus.DoesNotExist:
                            messages.warning(request, '⚠️ "New Grantee" status not found. Grantee status not updated.')


                    note = f'Status changed from "{old_status_name}" to "{new_status_name}".'
                    if remarks:
                        note += f" Remarks: {remarks}"

                    ApplicationLog.objects.create(
                        application=application,
                        user=request.user,
                        action='status changed',
                        note=note
                    )

                    messages.success(request, "✅ Application status was successfully updated and logged.")
                else:
                    messages.info(request, "Status unchanged, no update performed.")

            except AppStatus.DoesNotExist:
                messages.error(request, "⚠️ Invalid status selected.")
        else:
            messages.error(request, "⚠️ No status selected.")

    return HttpResponseRedirect(reverse('view-application', args=[unique_id]))


def get_educ_year_levels(request):
    educ_level_id = request.GET.get('educ_level_id')
    print("Received educ_level_id:", educ_level_id)
    choices = []

    if educ_level_id:
        try:
            educ_level = EducLevel.objects.get(id=educ_level_id)
            print("EducLevel name:", educ_level.educ_level)
            name = educ_level.educ_level.lower().replace(" ", "")
            if 'elementary' in name:
                choices = [(f'Grade {i}', f'Grade {i}') for i in range(1, 7)]
            elif 'highschool' in name:
                choices = [(f'Grade {i}', f'Grade {i}') for i in range(7, 13)]
            elif 'college' in name:
                choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year',
                            f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year' if i == 3 else f'{i}th Year')
                           for i in range(1, 7)]
            elif 'graduate' in name:
                choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year',
                            f'{i}st Year' if i == 1 else f'{i}nd Year' if i == 2 else f'{i}rd Year') for i in range(1, 4)]
            elif 'tech' in name or 'voc' in name:
                choices = [(f'{i}st Year' if i == 1 else f'{i}nd Year', f'{i}st Year' if i == 1 else f'{i}nd Year') for i in range(1, 3)]

        except EducLevel.DoesNotExist:
            pass

    return JsonResponse([{'value': val, 'display': disp} for val, disp in choices], safe=False)



class ApplicationAjaxDatatableView(AjaxDatatableView):
    model = Application
    title = 'Grantee Application Form'

    initial_order = [["id", "asc"], ]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
    {'name': 'id', 'visible': True, 'title': 'Application ID','orderable': True},
    {'name': 'profile', 'visible': True, 'title': 'Full Name', 'className': 'text-center', 'searchable': True},
    {"name": "program", "title": "Program", "orderable": True, "searchable": True},
    {"name": "app_school", "title": "School", "orderable": True, "searchable": True},
    {"name": "date_applied", "title": "Date Applied", "orderable": True, "searchable": True},
    {"name": "schoolyr_applied", "title": "School Year Applied", "orderable": True, "searchable": True},
    # {"name": "course", "title": "Course", "orderable": True, "searchable": True},
    # {"name": "schoolyr_approved", "title": "School Year Approved", "orderable": True, "searchable": True},
    {"name": "status", "title": "Status", "orderable": True, "searchable": True},
    {"name": "tools", "title": "Actions", "orderable": False, "searchable": False,},
    ]

    def filter_queryset(self, params, qs):

        

        qs = super().filter_queryset(params, qs)

        profile = self.request.GET.get('profile')
        program = self.request.GET.get('program')
        app_school = self.request.GET.get('app_school')
        educ_level = self.request.GET.get('educ_level')
        status = self.request.GET.get('status')

        
        date_applied_from = self.request.GET.get('date_applied_from')
        date_applied_to = self.request.GET.get('date_applied_to')
        date_approved_from = self.request.GET.get('date_approved_from')
        date_approved_to = self.request.GET.get('date_approved_to')

        
        if profile:
            qs = qs.filter(profile__id=profile)
        if program:
            qs = qs.filter(program__id=program)
        if app_school:
            qs = qs.filter(app_school__id=app_school)
        if educ_level:
            qs = qs.filter(educ_level__id=educ_level)
        if status:
            qs = qs.filter(status__id=status)

       
        if date_applied_from:
            date_applied_from_parsed = parse_date(date_applied_from)
            if date_applied_from_parsed:
                qs = qs.filter(date_applied__gte=date_applied_from_parsed)

        if date_applied_to:
            date_applied_to_parsed = parse_date(date_applied_to)
            if date_applied_to_parsed:
                qs = qs.filter(date_applied__lte=date_applied_to_parsed)

        
        if date_approved_from:
            date_approved_from_parsed = parse_date(date_approved_from)
            if date_approved_from_parsed:
                qs = qs.filter(date_approved__gte=date_approved_from_parsed)

        if date_approved_to:
            date_approved_to_parsed = parse_date(date_approved_to)
            if date_approved_to_parsed:
                qs = qs.filter(date_approved__lte=date_approved_to_parsed)

        return qs

  
    def customize_row(self, row, obj):
        edit_url = reverse('update-application', kwargs={'unique_id': obj.unique_id})
        delete_url = reverse('delete-application', kwargs={'unique_id': obj.unique_id})
        view_url = reverse('view-application', kwargs={'unique_id': obj.unique_id})
        history_url = reverse('application-history', kwargs={'unique_id': obj.unique_id})



        row['tools'] = (
            f'<div class="btn-group">'
            f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{edit_url}\'">'
            f'<i class="fas fa-pencil-alt"></i> Edit</button>'
            f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{view_url}\'">'
            f'<i class="far fa-eye"></i> View</button>'
            f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="{delete_url}">'
            f'<i class="fas fa-trash"></i> Delete</button>'
             f'<button type="button" class="update-data btn btn-sm btn-outline-secondary mb-0" onclick="window.location.href=\'{history_url}\'">'
            f'<i class="fas fa-history"></i> History</button>'
            f'</div>'
        )
        return row

class ApplicationCreateView(BSModalCreateView):
    template_name = 'pages/application/create_application.html'
    form_class = ApplicationForm
    success_message = 'Application was successfully created.'
    success_url = reverse_lazy('application')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = AttachmentFormSet(self.request.POST, self.request.FILES, prefix='attachment_set')
        else:
            context['formset'] = AttachmentFormSet(prefix='attachment_set')
        context['segment'] = 'application'
        context['mode'] = 'Create'
        context['options'] = get_settings()
        return context

    def form_valid(self, form):
        self.object = form.save(commit=False)
        formset = AttachmentFormSet(self.request.POST, self.request.FILES, prefix='attachment_set')

        if self.request.user.is_authenticated:
            form.instance.updated_by = self.request.user

        if formset.is_valid():
            self.object.save()

          
            ApplicationLog.objects.create(
                application=self.object,
                user=self.request.user,
                action="Created",
                note=f"Initial status: {self.object.status.app_status}" if self.object.status.app_status else "Initial status: None"
            )


            attachments = formset.save(commit=False)
            for attachment in attachments:
                attachment.application = self.object
                attachment.save()

            return super().form_valid(form)
        else:
            return self.render_to_response(self.get_context_data(form=form, formset=formset))




class ApplicationUpdateView(BSModalUpdateView):
    model = Application
    form_class = ApplicationForm
    template_name = 'pages/application/update_application.html'
    success_message = 'Application has been successfully updated.'
    success_url = reverse_lazy('application')


    def get_object(self, queryset=None):
        return get_object_or_404(Application, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx['formset'] = AttachmentFormSet(self.request.POST, self.request.FILES, instance=self.object, prefix='attachment_set')
        else:
            ctx['formset'] = AttachmentFormSet(instance=self.object, prefix='attachment_set')
        ctx['segment'] = 'application'
        ctx['mode'] = 'Update'
        ctx['options'] = get_settings()
        return ctx

    def form_valid(self, form):
        print("✅ form_valid called")
        old_instance = Application.objects.get(pk=self.object.pk)
        
        context = self.get_context_data()
        formset = context['formset']
        
        
        if self.request.user.is_authenticated:
            form.instance.updated_by = self.request.user


        if formset.is_valid():
            with transaction.atomic():
                self.object = form.save()
                
                old_status = old_instance.status
                new_status = self.object.status
                
                if old_status != new_status:
                    ApplicationLog.objects.create(
                        application=self.object,
                        user=self.request.user,
                        action='status changed',
                        note=f'Status changed from "{old_status}" to "{new_status}"'
                    )
                
           
                attachments = formset.save(commit=False)
                for attachment in attachments:
                    attachment.application = self.object
                    attachment.save()
                for attachment in formset.deleted_objects:
                    attachment.delete()
            
            return super().form_valid(form)
        
        return self.form_invalid(form)


    def get_success_url(self):
        return reverse_lazy('application')  

class ApplicationDeleteView(BSModalDeleteView):
  model = Application
  template_name = 'layouts/form-data-delete.html'   
  success_message = 'Application was successfully deleted.'
  success_url = reverse_lazy('application')

  def get_object(self, queryset=None):
      return get_object_or_404(Application, unique_id=self.kwargs.get('unique_id'))

  def get_context_data(self, **kwargs):
      ctx = super(ApplicationDeleteView, self).get_context_data(**kwargs)
      ctx['segment'] = 'Application'
      ctx['mode'] = 'Delete'
      ctx['options'] = get_settings()
      ctx['object_name'] = self.object.profile  
      return ctx
  

class ApplicationHistoryView(LoginRequiredMixin, ListView):
    model = ApplicationLog
    template_name = 'pages/application/application_history.html'
    context_object_name = 'logs'

    def get_queryset(self):
        self.application = get_object_or_404(Application, unique_id=self.kwargs['unique_id'])
        return ApplicationLog.objects.filter(application=self.application).order_by('-timestamp')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['application'] = self.application
        
        
        for log in context['logs']:
            if log.note and "Remarks:" in log.note:
                parts = log.note.split("Remarks:", 1)
                log.note_clean = parts[0].strip(" .")  
                log.remarks = parts[1].strip()
            else:
                log.note_clean = log.note
                log.remarks = None

        context['options'] = get_settings()
        return context

# ===========New  Version =============================================

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])

def records(request):
  template = 'pages/application/table-modal-lg.html'
  form = GranteeListForm(request.GET or None)
  
  

  context = {
    'segment' : 'Records',
    'uri' : 'grantees-records',
    'options': get_settings(),
    'form': form,
    
    
  }
  return render(request, template, context)

class RecordsGranteeAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantees'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'picture', 'title': 'Pic', 'searchable': False, 'orderable': False, 'visible': True, 'className': 'text-center', },
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'className': 'text-center', 'searchable': True, 'max_length': 40,},
    {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFPCAA', 'width': '250px', 'max_length': 40, },
    {'name': 'sex', 'visible': True, 'width': '250px' },
    {'name': 'fulladdress','title': 'Full Address', 'searchable': True, 'max_length': 70, },
    {'name': 'cp_number', 'visible': True, 'width': '250px' },
    {'name': 'grantee_status', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },    
  ]

  def get_queryset(self, request=None):
    queryset = super().get_queryset()

   
    grantee_id = self.request.GET.get('grantee')
    status = self.request.GET.get('grantee_status')

    
    if grantee_id:
        queryset = queryset.filter(id=grantee_id)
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

    records_url = reverse('grantee-records', kwargs={'grantee_uuid': obj.unique_id})
    view_url = reverse('view-grantee', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
      f'<div class="btn-group">'
      f'<a type="button" class="btn btn-sm btn-outline-secondary mb-0" href="{view_url}"><i class="far fa-eye"></i> Details</a>'
      f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{records_url}\'">'
      f'<i class="fas fa-wallet"></i> Records</button>'
      f'</div>'
    )
    return row

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def educ_records(request, grantee_uuid):
    grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
    application = Application.objects.filter(profile=grantee).order_by('-created_at').first()

    # Count total applications for this grantee
    num_records = Application.objects.filter(profile=grantee).count()

    template = 'pages/application/records.html'
    context = {
        'segment': 'Records',
        'uri': 'grantee-record',
        'options': get_settings(),
        'grantee': grantee,
        'application': application,
        'num_records': num_records,
    }
    return render(request, template, context)

class RecordsAjaxDatatableView(AjaxDatatableView):
  model = Application
  title = 'Application'

  initial_order = []
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    # {'name': 'id', 'visible': True, 'title': 'Application Number', 'orderable': True},
    {"name": "program", "title": "Program", "orderable": True, "searchable": True},
    {"name": "app_school", "title": "School", "orderable": True, "searchable": True},
    {"name": "date_applied", "title": "Date Applied", "orderable": True, "searchable": True},
    {"name": "educyr_level", "title": "Educational Year Level", "orderable": True, "searchable": True},
    {"name": "schoolyr_approved", "title": "School Year Approved", "orderable": True, "searchable": True},
    {"name": "status", "title": "Status", "orderable": True, "searchable": True},
    {"name": "tools", "title": "Actions", "orderable": False, "searchable": False,},    
  ]
  
  def get_initial_queryset(self, request=None):
    qs = super().get_initial_queryset(request)
    qs = qs.filter(profile__unique_id=self.kwargs['grantee_uuid']).order_by('-created_at')
    return qs
  
  def customize_row(self, row, obj):
    
        update_url = reverse('update-grantee-records', kwargs={'pk': obj.id, 'grantee_uuid': obj.profile.unique_id, })
        delete_url = reverse('delete-grantee-records', kwargs={'pk': obj.id, 'grantee_uuid': obj.profile.unique_id, })
        print_url = reverse('generate-application', kwargs={'unique_id': str(obj.unique_id)})




        row['tools'] = (
            f'<div class="btn-group">'
            f'<a href="{update_url}" class="btn btn-sm btn-info mb-0"><i class="fas fa-edit"></i> View</a>'
            f'<a href="{delete_url}" type="button" class="btn btn-sm btn-outline-danger mb-0 delete-data" data-form-url="{delete_url}"><i class="fas fa-trash"></i> Delete</a>'
            f'<a href="{print_url}" class="btn btn-sm btn-secondary mb-0" target="_blank"><i class="fas fa-print"></i> Print</a>'
            f'</div>'
        )
        print("DEBUG UNIQUE ID:", obj.unique_id)

    
        return row

class RecordsCreateView(BSModalCreateView):
    model = Application
    template_name = 'pages/application/create_record.html'
    form_class = ApplicationLimitedForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        grantee_uuid = self.kwargs.get('grantee_uuid')
        grantee = get_object_or_404(GranteeProfile, unique_id=grantee_uuid)

        if self.request.POST:
            context['formset'] = AttachmentFormSet(self.request.POST, self.request.FILES, prefix='attachment_set')
        else:
            context['formset'] = AttachmentFormSet(prefix='attachment_set')

        context.update({
            'grantee': grantee,
            'segment': 'Add Record',
            'mode': 'Create',
            'options': get_settings(),
            'num_records': Application.objects.filter(profile=grantee).count(),
        })
        return context

    def form_valid(self, form):
        formset = AttachmentFormSet(self.request.POST, self.request.FILES, prefix='attachment_set')
        grantee_uuid = self.kwargs.get('grantee_uuid')
        grantee = get_object_or_404(GranteeProfile, unique_id=grantee_uuid)
        form.instance.profile = grantee
        form.instance.status = AppStatus.objects.get(app_status='Pending')
        form.instance.updated_by = self.request.user

        if formset.is_valid():
            self.object = form.save()

            # Save attachments
            attachments = formset.save(commit=False)
            for attachment in attachments:
                attachment.application = self.object
                attachment.save()

            return redirect('grantee-records', grantee_uuid=grantee_uuid)

        return self.render_to_response(self.get_context_data(form=form, formset=formset))

    def get_success_url(self):
        return reverse('grantee-records', kwargs={'grantee_uuid': self.kwargs.get('grantee_uuid')})




class RecordsUpdateView(UpdateView):
    model = Application
    template_name = 'pages/application/update_record.html'
    form_class = ApplicationForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        grantee_uuid = self.kwargs.get('grantee_uuid')
        grantee = get_object_or_404(GranteeProfile, unique_id=grantee_uuid)

        if self.request.POST:
            context['formset'] = AttachmentFormSet(self.request.POST, self.request.FILES, instance=self.object, prefix='attachment_set')
        else:
            context['formset'] = AttachmentFormSet(instance=self.object, prefix='attachment_set')

        is_epa = hasattr(self.request.user, 'profile') and self.request.user.profile.role.role == 'EPA'

        context.update({
            'grantee': grantee,
            'options': get_settings(),
            'is_epa': is_epa,
            'application': self.object,  
            'segment': 'Update Record',
            'num_records': Application.objects.filter(profile=grantee).count(),
            'status_choices': AppStatus.objects.all() if is_epa else None
        })
        return context

    def form_valid(self, form):
        self.object = form.save(commit=False)
        formset = AttachmentFormSet(self.request.POST, self.request.FILES, instance=self.object, prefix='attachment_set')

        is_epa = hasattr(self.request.user, 'profile') and self.request.user.profile.role.role == 'EPA'


        if is_epa:
            new_status_id = self.request.POST.get('status')
            if new_status_id:
                try:
                    new_status = AppStatus.objects.get(id=new_status_id)
                    if self.object.status != new_status:
                        old_status = self.object.status.app_status if self.object.status else "None"
                        new_status_name = new_status.app_status

                        self.object.status = new_status
                        self.object.updated_by = self.request.user
                        self.object.save()

                        ApplicationLog.objects.create(
                            application=self.object,
                            user=self.request.user,
                            action='status changed',
                            note=f'Status changed from \"{old_status}\" to \"{new_status_name}\"'
                        )
                except AppStatus.DoesNotExist:
                    messages.error(self.request, 'Invalid status selected.')
                    return self.render_to_response(self.get_context_data(form=form, formset=formset))

        self.object.save()

        if formset.is_valid():
            formset.save()
        else:
            return self.render_to_response(self.get_context_data(form=form, formset=formset))

        messages.success(self.request, 'Record was successfully updated.')
        return redirect('grantee-records', grantee_uuid=self.kwargs.get('grantee_uuid'))




class RecordsDeleteView(BSModalDeleteView):
  model = Application
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Records details was successfully deleted.'

  def form_valid(self, form):
    self.object = self.get_object()
    self.object.delete()
    return redirect('grantee-records', grantee_uuid=self.kwargs.get('grantee_uuid'))

  def get_context_data(self, **kwargs):
    ctx = super(RecordsDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Application'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = str(self.object)
    return ctx
  
@login_required(login_url='login')
def generate_pdf_application(request, unique_id):
    try:
        application = Application.objects.get(unique_id=unique_id)
    except Application.DoesNotExist:
        return HttpResponse('Application not found', status=404)

    grantee = application.profile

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
        'afpcaa': grantee.grantee_afpcaa if grantee else None,
        'dependents': grantee.grantee_afpcaa.dependent_afpcaa.all() if grantee.grantee_afpcaa else None,
        'guardian': grantee.grantee_guardian if grantee else None,
        'picture_base64': picture_base64,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'grantee_photo_base64': image_data,
    }

    # Render template to HTML
    html_content = render_to_string('pages/application/print_record.html', context)

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="GranteeProfile_{grantee.fullname}.pdf"'

    pisa_status = pisa.CreatePDF(html_content, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response



  