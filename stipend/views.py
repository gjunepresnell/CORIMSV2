import datetime
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from .models import *
from .forms import *
from home.models import *
from home.functions import *
from home.decorators import *
from grantees.models import *
from django.contrib import messages
from django.forms.models import model_to_dict
from django.core import serializers
from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView,
  BSModalReadView,
)
from django.urls import reverse
from django.db.models import Sum

# Create your views here.

def is_ajax(meta):
  if 'HTTP_X_REQUESTED_WITH' not in meta:
    return False
  if meta['HTTP_X_REQUESTED_WITH'] == 'XMLHttpRequest':
    return True
  return False

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def stipends(request):
  template = 'pages/stipends/table-modal-lg.html'
  context = {
    'segment' : 'Stipends',
    'uri' : 'grantees-stipends',
    'options': get_settings(),
  }
  return render(request, template, context)

class GranteeAjaxDatatableView(AjaxDatatableView):
  model = Stipend
  title = 'Grantees'
  
  initial_order = [["updated_at", "desc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'updated_at', 'visible': False, 'orderable': True},
    {'name': 'grantee', 'foreign_field': 'application__profile', 'visible': True, 'title': 'Grantee', 'className': 'text-center', 'searchable': True, 'max_length': 40,},
    {'name': 'stipend_source', 'foreign_field': 'stipend_source__stipend_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'mode_payment', 'foreign_field': 'mode_payment__mode', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'amount', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-right', },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },    
  ]
  
  def customize_row(self, row, obj):
    if obj.payment_status:
      if obj.payment_status.status == 'Paid':
        row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
      elif obj.payment_status.status == 'Pending':
        row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
      else:
        row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'
    row['amount'] = f'{format_currency(obj.amount)}'
    stipend_url = reverse('grantee-stipends', kwargs={'grantee_uuid': obj.application.profile.unique_id})
    view_url = reverse('view-grantee', kwargs={'unique_id': obj.application.profile.unique_id})
    row['tools'] = (
      f'<div class="btn-group">'
      f'<a type="button" class="btn btn-sm btn-outline-secondary mb-0" href="{view_url}"><i class="far fa-eye"></i> Details</a>'
      f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{stipend_url}\'">'
      f'<i class="fas fa-wallet"></i> Stipends</button>'
      f'</div>'
    )
    return row
  
  def get_initial_queryset(self, request=None):
    qs = super().get_initial_queryset(request)
    qs = qs.filter(is_active=True).exclude(payment_status=PaymentStatus.objects.get(status='Paid')).order_by('-updated_at')
    # office = request.user.users_profile.office    
    # if request.user.groups.filter(name='Admin').exists() or request.user.groups.filter(name='Approver').exists():
    #   qs = qs.filter(office=office)
    return qs

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def grantee_stipends(request, grantee_uuid):
  grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
  application = Application.objects.filter(profile=grantee).order_by('-created_at').first()
  stipends = Stipend.objects.filter(application__profile=grantee, is_active=True).order_by('-created_at')
  num_stipends = Stipend.objects.filter(application__profile=grantee, is_active=True, payment_status = PaymentStatus.objects.get(status="Paid")).count()
  total_amount = Stipend.objects.filter(application__profile=grantee, is_active=True, payment_status = PaymentStatus.objects.get(status="Paid")).aggregate(total_value=Sum('amount'))['total_value'] or 0.00
  template = 'pages/stipends/grantee-stipends.html'
  context = {
    'segment' : 'Stipends',
    'uri' : 'grantee-stipends',
    'options': get_settings(),
    'grantee': grantee,
    'application': application,
    'stipends': stipends,
    'num_stipends': num_stipends,
    'total_amount': format_currency(total_amount),
  }
  return render(request, template, context)

class StipendsAjaxDatatableView(AjaxDatatableView):
  model = Stipend
  title = 'Stipends'
  
  initial_order = []
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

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
  
  def customize_row(self, row, obj):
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
        view_url = reverse('view-grantee-stipend', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        update_url = reverse('update-grantee-stipends', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        delete_url = reverse('delete-grantee-stipends', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        row['tools'] = (
          f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
          f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" data-form-url="{view_url}"><i class="fas fa-eye"></i> View</a></li>'
          f'<li><a href="#" type="button" class="dropdown-item bs-modal update-data" data-form-url="{update_url}"><i class="fas fa-edit"></i> Update</a></li>'
          f'<li><a href="#" type="button" class="dropdown-item bs-modal text-danger delete-data" data-form-url="{delete_url}"><i class="fas fa-trash"></i> Delete</a></li>'
          f'</ul></div>'
        )
      else:
        row['tools'] = ''
    else:
      row['tools'] = ''
    row['amount'] = f'{format_currency(obj.amount)}'
    
    
    return row

class StipendCreateView(BSModalCreateView):
  model = Stipend
  template_name = 'layouts/form-data.html'
  form_class = EPAStipendForm
  
  def get_form_kwargs(self):
    kwargs = super(StipendCreateView, self).get_form_kwargs()
    kwargs['grantee_uuid'] = self.kwargs.get('grantee_uuid')
    return kwargs
  
  def form_valid(self, form):
    form.instance.payment_status = PaymentStatus.objects.get(status='Pending')
    form.save()
    messages.success(self.request, 'Stipend details was successfully created.')
    return redirect('grantee-stipends', grantee_uuid=self.kwargs.get('grantee_uuid'))
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipends'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class StipendReadView(BSModalReadView):
  model = Stipend
  template_name = 'pages/stipends/view-data.html'
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendReadView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipend'
    # ctx['stipend2'] = serializers.serialize("python", self.object)
    ctx['mode'] = 'Read'
    ctx['options'] = get_settings()
    return ctx
  
class StipendUpdateView(BSModalUpdateView):
  model = Stipend
  # template_name = 'layouts/form-data.html'
  template_name = 'pages/stipends/form-data.html'
  form_class = StipendUpdateForm
  
  def form_valid(self, form):
    form.save()
    messages.success(self.request, 'Stipend status was successfully updated.')
    return redirect('grantee-stipends', grantee_uuid=self.kwargs.get('grantee_uuid'))
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipends'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx

class StipendDeleteView(BSModalDeleteView):
  model = Stipend
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Stipend details was successfully deleted.'
  
  def form_valid(self, form):
    self.object = self.get_object()
    self.object.delete()
    return redirect('grantee-stipends', grantee_uuid=self.kwargs.get('grantee_uuid'))
  
  def get_context_data(self, **kwargs):
    ctx = super(StipendDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Stipends'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = str(self.object)
    return ctx