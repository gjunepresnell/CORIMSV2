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
from application.models import  GranteeProfile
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





@login_required(login_url='login')
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])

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
    {'name': 'fullname', 'title': 'Full Name', 'searchable': True, 'orderable': True, 'className': 'text-center'},


    {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFPCAA', 'width': '250px', 'max_length': 40, },
    {'name': 'sex', 'visible': True, 'width': '250px' },
    {'name': 'fulladdress','title': 'Full Address', 'searchable': True, 'max_length': 70, },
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
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def educ_records(request, grantee_uuid):
    grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
    application = Application.objects.filter(profile=grantee).order_by('-created_at').first()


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
            f'<button type="button" class="btn btn-sm btn-outline-danger mb-0 delete-data" data-form-url="{delete_url}"><i class="fas fa-trash"></i> Delete</button>'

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
    form_class = ApplicationLimitedForm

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
    success_message = 'Application was successfully deleted.'

    def get_object(self, queryset=None):
        return get_object_or_404(
            Application,
            pk=self.kwargs.get('pk'),
            profile__unique_id=self.kwargs.get('grantee_uuid')
        )

    def get_success_url(self):
        return reverse_lazy('grantee-records', kwargs={'grantee_uuid': self.kwargs.get('grantee_uuid')})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['segment'] = 'Application'
        ctx['mode'] = 'Delete'
        ctx['options'] = get_settings()
        ctx['object_name'] = self.object.program
        return ctx

  
  
  
@login_required(login_url='login')
def generate_pdf_application(request, unique_id):
    try:
        application = Application.objects.get(unique_id=unique_id)
    except Application.DoesNotExist:
        return HttpResponse('Application not found', status=404)

    grantee = application.profile

   
    if grantee.picture and grantee.picture.path:
        try:
            with open(grantee.picture.path, "rb") as image_file:
                picture_base64 = base64.b64encode(image_file.read()).decode('utf-8')
        except Exception:
            picture_base64 = ""
    else:
        picture_base64 = ""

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

   
    html_content = render_to_string('pages/application/print_record.html', context)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="GranteeProfile_{grantee.fullname}.pdf"'

    pisa_status = pisa.CreatePDF(html_content, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response



  