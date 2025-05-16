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
from django.urls import reverse

@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def application(request):
    form = ApplicationFilterForm(request.GET or None)  # For filtering
    application_form = ApplicationForm(request.POST or None)  # For creating a new application

    if application_form.is_valid():
        # Handle form submission for creating a new application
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
    application =  Application.objects.get(unique_id=unique_id)
    attachments = application.attachment_engagement.all()

    context = {
        'title': 'Application Record',
        'uri': 'view_application',
        'options': get_settings(),
        'application': application,
        'attachments': attachments,
    }
    return render(request, template, context)

class ApplicationAjaxDatatableView(AjaxDatatableView):
    model = Application
    title = 'Grantee Application Form'

    initial_order = [["id", "asc"], ]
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

        # Apply filters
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

class ApplicationCreateView(BSModalCreateView):
    template_name = 'pages/application/create_application.html'
    form_class = ApplicationForm
    success_message = 'Application was successfully created.'
    success_url = reverse_lazy('application')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = AttachmentFormSet(self.request.POST, self.request.FILES,prefix='attachment_set')
        else:
            context['formset'] = AttachmentFormSet(prefix='attachment_set')
        context['segment'] = 'application'
        context['mode'] = 'Create'
        context['options'] = get_settings()
        return context

    def form_valid(self, form):
      self.object = form.save(commit=False)
      formset = AttachmentFormSet(
          self.request.POST,
          self.request.FILES,
          prefix='attachment_set'  
      )

      if formset.is_valid():
          self.object.save()  
          attachments = formset.save(commit=False)
          for attachment in attachments:
              attachment.application = self.object
              attachment.save()
          return super().form_valid(form)
      else:
          return self.form_invalid(form)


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
        context = self.get_context_data()
        formset = context['formset']
        if formset.is_valid():
            self.object = form.save()
            attachments = formset.save(commit=False)
            for attachment in attachments:
                attachment.application = self.object
                attachment.save()
            for attachment in formset.deleted_objects:
                attachment.delete()
            return super().form_valid(form)
        else:
            return self.form_invalid(form)


    def get_success_url(self):
        return reverse_lazy('application')  # Redirect after saving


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
      ctx['object_name'] = self.object.profile  # Or whatever field identifies the Guardian
      return ctx
  