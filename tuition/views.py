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
  BSModalDeleteView
)
from django.urls import reverse
from django.db.models import Sum


def is_ajax(meta):
  if 'HTTP_X_REQUESTED_WITH' not in meta:
    return False
  if meta['HTTP_X_REQUESTED_WITH'] == 'XMLHttpRequest':
    return True
  return False

@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def tuitions(request):
  template = 'pages/tuition/table-modal-lg.html'
  context = {
    'segment' : 'Tuitions',
    'uri' : 'grantees-tuitions',
    'options': get_settings(),
  }
  return render(request, template, context)

class TuitionGranteeAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantees'
  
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
  
  def customize_row(self, row, obj):
    row['picture'] = f'<a href="{ obj.picture.url }" target="_blank"><img class="img-fluid img-circle" width="50" src="{ obj.picture.url }" alt="User profile picture"></a>'
    row['fulladdress'] = f"{obj.house_number} {obj.street} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"
    # Display AFPCAA full name properly
    if obj.grantee_afpcaa:
      afpcaa = obj.grantee_afpcaa
      row['grantee_afpcaa'] = f"{afpcaa.afpcaa_rank} {afpcaa.afpcaa_first_name} {afpcaa.afpcaa_middle_name or ''} {afpcaa.afpcaa_last_name} {afpcaa.afpcaa_ext_name or ''} {afpcaa.afpcaa_bos}"
    else:
      row['grantee_afpcaa'] = "N/A"

    tuition_url = reverse('grantee-tuition', kwargs={'grantee_uuid': obj.unique_id})
    view_url = reverse('view-grantee', kwargs={'unique_id': obj.unique_id})

    row['tools'] = (
      f'<div class="btn-group">'
      f'<a type="button" class="btn btn-sm btn-outline-secondary mb-0" href="{view_url}"><i class="far fa-eye"></i> Details</a>'
      f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{tuition_url}\'">'
      f'<i class="fas fa-wallet"></i> Tuition</button>'
      f'</div>'
    )
    return row


@login_required(login_url='login')
@allowed_users(allowed_roles=['Super Administrator', 'EPA', 'Finance', 'EBSO'])
def grantee_tuitions(request, grantee_uuid):
    grantee = GranteeProfile.objects.get(unique_id=grantee_uuid)
    application = Application.objects.filter(profile=grantee).order_by('-created_at').first()
    tuitions = TuitionFee.objects.filter(application__profile=grantee, is_active=True).order_by('-created_at')

    paid_status = PaymentStatus.objects.get(status="Paid")

    num_tuitions = TuitionFee.objects.filter(
        application__profile=grantee,
        is_active=True,
        payment_status=paid_status
    ).count()

    total_amount = TuitionFee.objects.filter(
        application__profile=grantee,
        is_active=True,
        payment_status=paid_status
    ).aggregate(total_value=Sum('amount'))['total_value'] or 0.00

    template = 'pages/tuition/grantee-tuitions.html'
    context = {
        'segment': 'Tuitions',
        'uri': 'grantee-tuition',
        'options': get_settings(),
        'grantee': grantee,
        'application': application,
        'tuitions': tuitions,
        'num_tuitions': num_tuitions,
        'total_amount': format_currency(total_amount),
    }
    return render(request, template, context)


class TuitionsAjaxDatatableView(AjaxDatatableView):
  model = TuitionFee
  title = 'Tuitions'

  initial_order = []
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'date_processed', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'tuition_source', 'foreign_field': 'tuition_source__tuition_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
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
        update_url = reverse('update-grantee-tuition', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        delete_url = reverse('delete-grantee-tuition', kwargs={'pk': obj.id, 'grantee_uuid': obj.application.profile.unique_id, })
        row['tools'] = (
          f'<div class="btn-group">'
          f'<a href="#" type="button" class="btn btn-sm btn-info mb-0 update-data" data-form-url="{update_url}"><i class="fas fa-edit"></i> Update</a>'
          f'<a href="#" type="button" class="btn btn-sm btn-outline-danger mb-0 delete-data" data-form-url="{delete_url}"><i class="fas fa-trash"></i> Delete</a>'
          f'</div>'
        )
      else:
        row['tools'] = ''
    else:
      row['tools'] = ''
    row['amount'] = f'{format_currency(obj.amount)}'
    
    
    return row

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
    ctx['segment'] = 'Tuitions'
    ctx['mode'] = 'Create'
    ctx['options'] = get_settings()
    return ctx

class TuitionUpdateView(BSModalUpdateView):
  model = TuitionFee
  template_name = 'layouts/form-data.html'
  form_class = TuitionUpdateForm

  def form_valid(self, form):
    form.save()
    messages.success(self.request, 'Tuition status was successfully updated.')
    return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))

  def get_context_data(self, **kwargs):
    ctx = super(TuitionUpdateView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuitions'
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
    return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))

  def get_context_data(self, **kwargs):
    ctx = super(TuitionDeleteView, self).get_context_data(**kwargs)
    ctx['segment'] = 'Tuitions'
    ctx['mode'] = 'Delete'
    ctx['options'] = get_settings()
    ctx['object_name'] = str(self.object)
    return ctx