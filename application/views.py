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
from django.db.models import OuterRef, Subquery



def ajax_get_educyr_level_info(request):
    educyr_level_id = request.GET.get('educyr_level_id')
    semester = ''

    if educyr_level_id:
        try:
            grade_level = EducGradeLevel.objects.get(id=educyr_level_id)
            semester = grade_level.semester or ''
        except EducGradeLevel.DoesNotExist:
            semester = ''

    return JsonResponse({'semester': semester})



def ajax_get_educyr_levels(request):
    educ_level_id = request.GET.get('educ_level_id')
    results = []

    if educ_level_id:
        # Get distinct educ_grade_level names
        grade_names = (
            EducGradeLevel.objects
            .filter(educ_level_id=educ_level_id)
            .order_by('educ_grade_level')
            .values_list('educ_grade_level', flat=True)
            .distinct()
        )

        
        for name in grade_names:
            obj = (
                EducGradeLevel.objects
                .filter(educ_level_id=educ_level_id, educ_grade_level=name)
                .first()
            )
            if obj:
                results.append({'id': obj.id, 'name': obj.educ_grade_level})

    return JsonResponse(results, safe=False)





def ajax_get_semesters(request):
    educ_level_id = request.GET.get('educ_level_id')
    grade_level = request.GET.get('educ_grade_level')

    semesters = EducGradeLevel.objects.filter(
        educ_level_id=educ_level_id,
        educ_grade_level=grade_level
    ).exclude(semester__isnull=True)\
     .exclude(semester__exact='')\
     .values_list('semester', flat=True).distinct()

    return JsonResponse({
        'semesters': sorted(set(s.strip() for s in semesters))  
    })





@login_required(login_url='login')
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])

def records(request):
    template = 'pages/application/table-modal-lg.html'
    form = GranteeListForm(request.GET or None)

    


    context = {
        'segment': 'Records',
        'uri': 'grantees-records',
        'options': get_settings(),
        'form': form,
       
    }

    return render(request, template, context)


class RecordsGranteeAjaxDatatableView(AjaxDatatableView):
    model = GranteeProfile
    title = 'Grantees'

    initial_order = [["id", "asc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'picture', 'title': 'Pic', 'searchable': False, 'orderable': False, 'visible': True, 'className': 'text-center', },
        {'name': 'fullname', 'title': 'Full Name', 'searchable': True, 'orderable': True, 'className': 'text-center'},
        {'name': 'latest_school', 'title': 'School', 'searchable': False, 'orderable': False, 'className': 'text-center'},
        {'name': 'educ_year_level', 'title': 'Year Level', 'searchable': False, 'orderable': False, 'className': 'text-center'},
        {'name': 'school_year', 'title': 'School Year', 'searchable': False, 'orderable': False, 'className': 'text-center'},
        {'name': 'application_status', 'title': 'Application Status', 'searchable': False, 'orderable': False, 'className': 'text-center'},
        {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px'},
    ]

    def get_initial_queryset(self, request=None):
        latest_app = Application.objects.filter(
            profile=OuterRef('pk')
        ).order_by('-created_at')

        queryset = GranteeProfile.objects.annotate(
            latest_status=Subquery(latest_app.values('status')[:1]),
            latest_school=Subquery(latest_app.values('app_school')[:1]),
            latest_educyr_level=Subquery(latest_app.values('educyr_level')[:1])
        )

      
        queryset = queryset.filter(grantee_status__grantee_status__in=[
            'New Grantee',
            'Continuing Grantee',
            'Graduated'
        ])


      
        app_status = self.request.GET.get('application_status')
        if app_status:
            queryset = queryset.filter(latest_status=app_status)

        school = self.request.GET.get('school')
        if school:
            queryset = queryset.filter(latest_school=school)

        year_level = self.request.GET.get('year_level')
        if year_level:
            queryset = queryset.filter(latest_educyr_level=year_level)

        grantee = self.request.GET.get('grantee')
        if grantee:
            queryset = queryset.filter(id=grantee)

        return queryset.distinct()




    def customize_row(self, row, obj):
        row['fullname'] = f"{obj.lastname}, {obj.firstname} {obj.middle_name or ''} {obj.ext_name or ''}".strip()
        row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'

        latest_application = obj.granteeprofile.order_by('-created_at').first()

        if latest_application:
            row['latest_school'] = str(latest_application.app_school) if latest_application.app_school else "N/A"
            row['application_status'] = str(latest_application.status) if latest_application.status else "N/A"
            row['educ_year_level'] = str(latest_application.educyr_level) if latest_application.educyr_level else "N/A"
            row['school_year'] = latest_application.schoolyr_applied or "N/A"
        else:
            row['latest_school'] = "N/A"
            row['application_status'] = "N/A"
            row['educ_year_level'] = "N/A"
            row['school_year'] = "N/A"

        records_url = reverse('grantee-records', kwargs={'grantee_uuid': obj.unique_id})
        view_url = reverse('view-grantee', kwargs={'unique_id': obj.unique_id})

        row['tools'] = (
            f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" onclick="window.location.href=\'{view_url}\'"><i class="fas fa-eye"></i> Details</a></li>'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" onclick="window.location.href=\'{records_url}\'"><i class="fas fa-eye"></i> Records</a></li>'
       
            f'</ul></div>'
        )
        return row





@login_required(login_url='login')
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
@login_required
def educ_records(request, grantee_uuid):
    grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
    application = Application.objects.filter(profile=grantee).order_by('-created_at').first()
    num_records = Application.objects.filter(profile=grantee).count()

    user = request.user
    role_obj = getattr(getattr(user, 'profile', None), 'role', None)
    user_role = getattr(role_obj, 'role', '').lower() if role_obj else ''

    allowed_roles = ['epa', 'admin', 'css', 'super administrator']
    can_add_record = user_role in allowed_roles #or user.is_superuser


    template = 'pages/application/records.html'
    context = {
        'segment': 'Records',
        'uri': 'grantee-record',
        'options': get_settings(),
        'grantee': grantee,
        'application': application,
        'num_records': num_records,
        'can_add_record': can_add_record,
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
    user = self.request.user
    user_role = getattr(getattr(user, 'profile', None), 'role', None)
    user_role_name = getattr(user_role, 'role', '').strip().upper()

    update_url = reverse('update-grantee-records', kwargs={'pk': obj.id, 'grantee_uuid': obj.profile.unique_id})
    delete_url = reverse('delete-grantee-records', kwargs={'pk': obj.id, 'grantee_uuid': obj.profile.unique_id})
    print_url = reverse('generate-application', kwargs={'unique_id': str(obj.unique_id)})

   
    year = obj.educyr_level.educ_grade_level if obj.educyr_level else "-"
    sem = obj.semester or ""
    row["educyr_level"] = f"{year} - {sem}" if sem else year

   
    tools = (
        f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" '
        f'data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
    )

   
    if user_role_name in ['CSS', 'EPA', 'ADMIN', 'SUPER ADMINISTRATOR']:
        tools += (
            f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" '
            f'onclick="window.location.href=\'{update_url}\'"><i class="fas fa-edit"></i> Update</a></li>'
            f'<li><a href="#" class="dropdown-item delete-data" data-form-url="{delete_url}">'
            f'<i class="fas fa-trash"></i> Delete</a></li>'
        )

    
    tools += (
        f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" '
        f'onclick="window.open(\'{print_url}\', \'_blank\')"><i class="fas fa-print"></i> Print</a></li>'
        f'</ul></div>'
    )

    row['tools'] = tools
    return row




class RecordsCreateView(LoginRequiredMixin, BSModalCreateView):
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

        is_form_valid = form.is_valid()
        is_formset_valid = formset.is_valid()

        if is_form_valid and is_formset_valid:
            self.object = form.save()

            attachments = formset.save(commit=False)
            for attachment in attachments:
                attachment.application = self.object
                attachment.save()

            messages.success(self.request, 'Record was successfully created.')
            return redirect('grantee-records', grantee_uuid=grantee_uuid)

        
        # for i, f in enumerate(formset):
        #     print(f"Formset [{i}] errors:", f.errors)
        # print("=================================\n")

        messages.error(self.request, "There was an error saving the record.")
        return self.render_to_response(self.get_context_data(form=form, formset=formset))









class RecordsUpdateView(UpdateView):
    model = Application
    template_name = 'pages/application/update_record.html'
    form_class = ApplicationLimitedForm

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # context['form'] = self.get_form()

        grantee_uuid = self.kwargs.get('grantee_uuid')
        grantee = get_object_or_404(GranteeProfile, unique_id=grantee_uuid)

        if self.request.method == 'POST':
            context['formset'] = AttachmentFormSet(
                self.request.POST, self.request.FILES,
                instance=self.object,
                prefix='attachment_set'
            )
        else:
            context['formset'] = AttachmentFormSet(
                instance=self.object,
                prefix='attachment_set'
            )

        is_epa = hasattr(self.request.user, 'profile') and self.request.user.profile.role.role == 'EPA','Super Administrator'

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
        self.object = form.save()

        formset = AttachmentFormSet(
            self.request.POST,
            self.request.FILES,
            instance=self.object,
            prefix='attachment_set'
        )

        if formset.is_valid():
            
            instances = formset.save(commit=False)
            for obj in formset.deleted_objects:
                obj.delete()
            for instance in instances:
                instance.updatedby = self.request.user
                instance.save()
            formset.save_m2m()
        else:
            return self.render_to_response(self.get_context_data(form=form, formset=formset))

       
        is_epa = hasattr(self.request.user, 'profile') and self.request.user.profile.role.role == 'EPA'
        if is_epa:
            new_status_id = self.request.POST.get('status')
            if new_status_id:
                try:
                    new_status = AppStatus.objects.get(id=new_status_id)
                    if self.object.status != new_status:
                        old_status = self.object.status.app_status if self.object.status else "None"
                        self.object.status = new_status
                        self.object.updated_by = self.request.user
                        self.object.save()
                        ApplicationLog.objects.create(
                            application=self.object,
                            user=self.request.user,
                            action='status changed',
                            note=f'Status changed from "{old_status}" to "{new_status.app_status}"'
                        )
                except AppStatus.DoesNotExist:
                    messages.error(self.request, 'Invalid status selected.')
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



  