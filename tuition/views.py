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
from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import (
  BSModalCreateView,
  BSModalUpdateView,
  BSModalDeleteView,
  BSModalReadView,
)
from django.urls import reverse
from django.db.models import Sum
from django.shortcuts import get_object_or_404


def is_ajax(meta):
  if 'HTTP_X_REQUESTED_WITH' not in meta:
    return False
  if meta['HTTP_X_REQUESTED_WITH'] == 'XMLHttpRequest':
    return True
  return False

from django.db.models import Q
from .models import TuitionFee, Application, TuitionSource, PaymentStatus, EBSOAcct
# from .forms import TuitionFilterForm

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def tuition(request):
  template = 'pages/tuition/table-modal-lg.html'
  context = {
    'segment' : 'Tuition',
    'uri' : 'grantee-tuition',
    'options': get_settings(),
    'form': TuitionFilterForm(),
  }
  return render(request, template, context)

class GranteeTuitionCreateView(BSModalCreateView):
  model = TuitionFee
  template_name = 'layouts/form-data.html'
  form_class = CreateTuitionForm
  
  def get_form_kwargs(self):
    kwargs = super(GranteeTuitionCreateView, self).get_form_kwargs()
    return kwargs
  
  def form_valid(self, form):
    form.instance.payment_status = PaymentStatus.objects.get(status='Pending')
    form.save()
    messages.success(self.request, 'Tuition details was successfully created.')
    return redirect('grantees-tuition')
  
  def get_context_data(self, **kwargs):
    ctx = super(GranteeTuitionCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class GranteeAjaxDatatableView(AjaxDatatableView):
  model = TuitionFee
  title = 'Grantees'
  
  initial_order = [["updated_at", "desc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'updated_at', 'visible': False, 'orderable': True},
    {'name': 'grantee', 'visible': True, 'title': 'Grantee', 'className': 'text-center', 'searchable': True,},
    {'name': 'tuition_source', 'foreign_field': 'tuition_source__tuition_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'mode_payment', 'foreign_field': 'mode_payment__mode', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
    {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'amount', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-right', },
    {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px', },    
  ]
  
  def customize_row(self, row, obj):
    grantee_url = reverse('view-grantee-tuition-data', kwargs={'grantee_uuid': obj.application.profile.unique_id})
    row['grantee'] = f'<a href="#" class="text-primary text-gradient font-weight-bold bs-modal view-grantee-tuition" data-form-url="{grantee_url}">{obj.application.profile}</a>'
    if obj.payment_status:
      if obj.payment_status.status == 'Paid':
        row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
      elif obj.payment_status.status == 'Pending':
        row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
      else:
        row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'
    row['amount'] = f'{format_currency(obj.amount)}'
    
    view_url = reverse('view-grantee-tuition', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
    if obj.payment_status.status != 'Paid':
      update_url = reverse('update-grantee-tuition', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
      delete_url = reverse('delete-grantee-tuition', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
      row['tools'] = (
        f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
        f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" data-form-url="{view_url}"><i class="fas fa-eye"></i> View</a></li>'
        f'<li><a href="#" type="button" class="dropdown-item bs-modal update-data" data-form-url="{update_url}"><i class="fas fa-edit"></i> Update</a></li>'
        f'<li><a href="#" type="button" class="dropdown-item bs-modal text-danger delete-data" data-form-url="{delete_url}"><i class="fas fa-trash"></i> Delete</a></li>'
        f'</ul></div>'
      )
    else:
      print_tuition_url = reverse('tuitions-approvals-pdf', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id})
      row['tools'] = (
        f'<div class="dropdown"><button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false"><i class="fas fa-sliders-h"></i></button><ul class="dropdown-menu">'
        f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" data-form-url="{view_url}"><i class="fas fa-eye"></i> View</a></li>'
        f'<li><a href="{ print_tuition_url }" type="button" class="dropdown-item print-data text-info" target="_blank"><i class="fas fa-print"></i> Print</a></li>'
        f'</ul></div>'
      )

    return row
  
  def get_initial_queryset(self, request=None):
    qs = super().get_initial_queryset(request=request)
    if not getattr(request, 'REQUEST', None):
      request.REQUEST = request.GET if request.method=='GET' else request.POST
    if 'grantee' in request.REQUEST and request.REQUEST.get('grantee'):
      qs = qs.filter(application__profile=int(request.REQUEST.get('grantee')))
    if 'mode_payment' in request.REQUEST and request.REQUEST.get('mode_payment'):
      qs = qs.filter(mode_payment=int(request.REQUEST.get('mode_payment')))
    if 'tuition_source' in request.REQUEST and request.REQUEST.get('tuition_source'):
      qs = qs.filter(tuition_source=int(request.REQUEST.get('tuition_source')))
    if 'payment_status' in request.REQUEST and request.REQUEST.get('payment_status'):
      qs = qs.filter(payment_status=int(request.REQUEST.get('payment_status')))
    if 'date_processed' in request.REQUEST and request.REQUEST.get('date_processed'):
      qs = qs.filter(date_processed=request.REQUEST.get('date_processed'))
    if 'period_covered' in request.REQUEST and request.REQUEST.get('period_covered'):
      qs = qs.filter(period_covered__icontains=request.REQUEST.get('period_covered'))
    if 'amount' in request.REQUEST and request.REQUEST.get('amount'):
      qs = qs.filter(amount__icontains=request.REQUEST.get('amount'))
    qs = qs.filter(is_active=True).order_by('-updated_at')
    return qs


class TuitionCreateView(BSModalCreateView):
  model = TuitionFee
  template_name = 'layouts/form-data.html'
  form_class = EPATuitionForm
  
  def get_form_kwargs(self):
    kwargs = super(TuitionCreateView, self).get_form_kwargs()
    kwargs['grantee_uuid'] = self.kwargs.get('grantee_uuid')
    return kwargs
  
  def form_valid(self, form):
    form.instance.payment_status = PaymentStatus.objects.get(status='Pending')
    form.save()
    messages.success(self.request, 'Tuition details was successfully created.')
    return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionCreateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx
  
class TuitionReadView(BSModalReadView):
  model = TuitionFee
  template_name = 'pages/tuition/view-data.html'
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionReadView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition'
    ctx['mode'] = 'Read'
    ctx['options'] = get_settings()
    return ctx
  
class TuitionUpdateView(BSModalUpdateView):
  model = TuitionFee
  template_name = 'pages/tuition/form-data.html'
  form_class = TuitionUpdateForm
  
  def form_valid(self, form):
    form.save()
    messages.success(self.request, 'Tuition status was successfully updated.')
    return redirect('grantees-tuition')
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition'
    ctx['mode'] = 'Update'
    ctx['options'] = get_settings()
    return ctx

class TuitionDeleteView(BSModalDeleteView):
  model = TuitionFee
  template_name = 'layouts/form-data-delete.html'
  success_message = 'Tuition details was successfully deleted.'
  
  def form_valid(self, form):
    self.object = self.get_object()
    self.object.delete()
    return redirect('grantees-tuition')
  
  def get_context_data(self, **kwargs):
    ctx = super(TuitionDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuition'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = str(self.object)
    return ctx

class GranteeTuitionReadView(BSModalReadView):
  model = GranteeProfile
  template_name = 'pages/tuition/view-grantee-tuition.html'  
  
  def get_object(self, queryset=None):
    return get_object_or_404(GranteeProfile, unique_id=self.kwargs.get('grantee_uuid'))
  
  def get_form_kwargs(self):
    kwargs = super(GranteeTuitionReadView, self).get_form_kwargs()
    kwargs['grantee_uuid'] = self.kwargs.get('grantee_uuid')
    return kwargs
  
  def get_context_data(self, **kwargs):
    ctx = super(GranteeTuitionReadView, self).get_context_data(**kwargs)
    application = Application.objects.filter(profile=self.object).order_by('-date_approved').first()
    tuition = TuitionFee.objects.filter(application__profile=self.object, is_active=True).order_by('-created_at')
    num_tuition = TuitionFee.objects.filter(application__profile=self.object, is_active=True, payment_status = PaymentStatus.objects.get(status="Paid")).count()
    total_amount = TuitionFee.objects.filter(application__profile=self.object, is_active=True, payment_status = PaymentStatus.objects.get(status="Paid")).aggregate(total_value=Sum('amount'))['total_value'] or 0.00
    ctx['application'] = application
    ctx['tuition'] = tuition
    ctx['num_tuition'] = num_tuition
    ctx['total_amount'] = format_currency(total_amount)
    ctx['segment'] = 'Grantee Tuition'
    ctx['mode'] = 'Read'
    ctx['options'] = get_settings()
    return ctx