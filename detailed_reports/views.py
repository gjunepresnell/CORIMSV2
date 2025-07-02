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

from stipend.models import *
from application.models import *
from grantees.models import *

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

from tuition.models import TuitionFee
# from tuition.forms import TuitionFeeForm
from home.functions import get_settings
from application.models import Application
from django.template.loader import render_to_string

from django.template.loader import render_to_string
from xhtml2pdf import pisa
import os
import base64
from home.decorators import allowed_users



@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO', 'CSS', 'Admin'])
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def approved_forms(request):
  #template = 'pages/stipends/table-modal-lg.html'
  template = 'pages/detailed_reports/approval_form.html'
  context = {
    'segment' : 'Approvals',
    'uri' : 'approvals',
    'options': get_settings(),
  }
  return render(request, template, context)

class GranteeAjaxDatatableView(AjaxDatatableView):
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
    {'name': 'cp_number', 'visible': True, 'width': '250px' },
    {'name': 'grantee_status', 'visible': True, 'width': '250px' },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },    
  ]
  
  def customize_row(self, row, obj):
    row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'
    row['fulladdress'] = f"{obj.house_number} {obj.street} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"
    # Display AFPCAA full name properly
    if obj.grantee_afpcaa:
      afpcaa = obj.grantee_afpcaa
      row['grantee_afpcaa'] = str(afpcaa)

    stipend_url = reverse('stipend-approvals', kwargs={'grantee_uuid': obj.unique_id})
    #tuition_url = reverse('view-tuition', kwargs={'unique_id': obj.unique_id})
    tuition_url = reverse('tuition-approvals', kwargs={'grantee_uuid': obj.unique_id})

    row['tools'] = (
      f'<div class="btn-group">'
      
      f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{stipend_url}\'">'
      f'<i class="fas fa-wallet"></i> Stipends</button>'
      f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{tuition_url}\'">'
      f'<i class="fas fa-wallet"></i> Tuitions</button>'
      f'</div>'
    )
    return row
  
#----------------------------Stipend-------------------------------------------------
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO', 'CSS', 'Admin'])
#@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def grantee_stipends(request, grantee_uuid):
  grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
  application = Application.objects.filter(profile=grantee).order_by('-created_at').first()
  stipends = Stipend.objects.filter(application__profile=grantee, is_active=True).order_by('-created_at')
 
  
  #template = 'pages/stipends/grantee-stipends.html'
  template = 'pages/detailed_reports/approval_stipend.html'
  context = {
    'segment' : 'Stipends',
    'uri' : 'grantee-stipends',
    'options': get_settings(),
    'grantee': grantee,
    'application': application,
    'stipends': stipends,
  }
  return render(request, template, context)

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

class StipendsApprovalAjaxDatatableView(AjaxDatatableView):
  model = Stipend
  title = 'Stipends'
  
  initial_order = []
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  # head of column to show stipends of grantee
  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'date_processed', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'stipend_source', 'foreign_field': 'stipend_source__stipend_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'mode_payment', 'foreign_field': 'mode_payment__mode', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'or_number', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'or_date', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'amount', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-right', },
    {'name': 'remarks', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },    
  ]
  
  def get_initial_queryset(self, request=None):
    qs = super().get_initial_queryset(request)
    qs = qs.filter(application__profile__unique_id=self.kwargs['grantee_uuid'], is_active=True).order_by('-created_at')
    return qs
  
  # Display Stipends

  def customize_row(self, row, obj):
    #link to Stipend PDF
    #print_stipend_url = reverse('stipends-approvals-pdf', kwargs={'application_uuid': obj.unique_id})
    print_stipend_url = reverse('stipends-approvals-pdf', kwargs={'pk': obj.id,'grantee_uuid': obj.application.profile.unique_id})
    if obj.date_processed:
      row['date_processed'] = f'{ obj.date_processed.strftime("%d %b %Y") }'
    else:
      row['date_processed'] = 'N/A'
    if obj.or_date:
      row['or_date'] = f'{ obj.or_date.strftime("%d %b %Y") }'
    else:
      row['or_date'] = 'N/A'
    if obj.payment_status:
      if obj.payment_status.status == 'Paid':
        row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
      elif obj.payment_status.status == 'Pending':
        row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
      else:
        row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'
      
      if obj.payment_status.status != 'Paid':
        #view_url = reverse('view-grantee-stipend', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        #update_url = reverse('update-grantee-stipends', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        #delete_url = reverse('delete-grantee-stipends', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        #row['tools'] = 'A'\
        row['tools'] = ''
      else:
        #row['tools'] = 'B'
        row['tools'] = (
          f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{print_stipend_url}\'">'
          f'<i class="fas fa-wallet"></i> Print</button>'
        )
    else:
      #row['tools'] = 'C'
      row['tools'] = ''
      row['amount'] = f'{format_currency(obj.amount)}'

    

    return row


  
# Print Grantee Stipend PDF
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO', 'CSS', 'Admin'])
def grantee_stipends_pdf(request, pk, grantee_uuid):
    # Get Application
    # try:
    #     record = Application.objects.get(profile__unique_id=grantee_uuid)
    # except Application.DoesNotExist:
    #     return HttpResponse('Grantee not found', status=404)

    # Get related Stipend
    stipend = Stipend.objects.get(id=pk)
    record = Application.objects.get(id=stipend.application.id)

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

    
    

    # Build context
    context = {
        #'grantee': grantee,
        'application': record,
        'stipend': stipend,
        
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        
    }

    # Render template to HTML
    html_content = render_to_string('pages/detailed_reports/approval_stipends_pdf.html', context)

    # Generate PDF
    response = HttpResponse(content_type='application/pdf')
    #response['Content-Disposition'] = f'inline; filename="GranteeProfile_{grantee.fullname}.pdf"'
    response['Content-Disposition'] = f'inline; filename="GranteeProfile_{record.profile.fullname}.pdf"'

    pisa_status = pisa.CreatePDF(html_content, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response

#----------------- Tuition Fee ------------------------------------

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO', 'Admin'])
def grantee_tuitions(request, grantee_uuid):
    grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
    application = Application.objects.filter(profile=grantee).order_by('-created_at').first()
    tuitions = TuitionFee.objects.filter(application__profile=grantee, is_active=True).order_by('-created_at')
    context = {
        'segment': 'Tuition',
        'title': 'Tuition',
        'uri': 'grantee-tuition',
        'options': get_settings(),
        'grantee': grantee,
        'application': application,
        'tuitions': tuitions,
    }
    return render(request, 'pages/detailed_reports/approval_tuition.html', context)

class TuitionApprovalAjaxDatatableView(AjaxDatatableView):
    model = TuitionFee
    title = 'Grantee Tuition Fee'
    initial_order = [["id", "asc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
    search_values_separator = '+'

    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'application', 'visible': True},
        {'name': 'tuition_source', 'visible': True},
        {'name': 'status', 'visible': True},
        {'name': 'date_processed', 'visible': True},
        {'name': 'payment_number', 'visible': True},
        {'name': 'account', 'visible': True},
        {'name': 'credits', 'title': 'Credits', 'visible': True, 'searchable': True, 'orderable': False},
        {'name': 'debits', 'title': 'Debits', 'visible': True, 'searchable': True, 'orderable': False},
        {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center'},
    ]

    def customize_row(self, row, obj):
        print_tuition_url = reverse('tuitions-approvals-pdf', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id})
        
        row['tools'] = (
            '<div class="btn-group">'
            f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{print_tuition_url}\'">'
            f'<i class="fas fa-wallet"></i> Print</button>'


            #f'<a href="{reverse("update-tuition", kwargs={"unique_id": obj.unique_id})}" '
            # 'class="btn btn-sm btn-outline-primary mb-0">'
            #'<i class="fas fa-pencil-alt"></i> Edit</a>'
            #f'<a href="{reverse("view-tuition", kwargs={"unique_id": obj.unique_id})}" '
            #'class="btn btn-sm btn-outline-primary mb-0">'
            #'<i class="fas fa-eye"></i> View</a>'
            #f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" '
            #f'data-form-url="{reverse("delete-tuition", kwargs={"unique_id": obj.unique_id})}">'
            #'<i class="fas fa-trash"></i> Delete</button>'

            '</div>'
        )

        row['credits'] = f"{obj.credit1 or 0} / {obj.credit2 or 0}"
        row['debits'] = f"{obj.debit1 or 0} / {obj.debit2 or 0}"
        return row
    
#Tuition Fee from 




# Print Grantee Tuition PDF
@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO', 'Admin'])
def grantee_tuitions_pdf(request, pk, grantee_uuid):
    tuitions = TuitionFee.objects.get(id=pk)
    application = Application.objects.get(id=tuitions.application.id)
    grantee = GranteeProfile.objects.get(id=application.profile.id)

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

    context = {
        'grantee': grantee,
        'application': application,
        'tuitions': tuitions,
        'picture_base64': picture_base64,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
    }

    html_content = render_to_string('pages/detailed_reports/approval_tuitions_pdf.html', context)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="Tuition_{grantee.fullname}.pdf"'

    pisa_status = pisa.CreatePDF(html_content, dest=response)

    if pisa_status.err:
        return HttpResponse('Error generating PDF', status=500)

    return response