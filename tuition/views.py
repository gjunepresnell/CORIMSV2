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
def tuitions(request):
    # tuition_qs = TuitionFee.objects.filter(is_active=True)

    # application_qs = Application.objects.filter(
    #     id__in=tuition_qs.values_list('application_id', flat=True).distinct()
    # )
    # tuition_source_qs = TuitionSource.objects.filter(
    #     id__in=tuition_qs.values_list('tuition_source_id', flat=True).distinct()
    # )
    # status_qs = PaymentStatus.objects.filter(
    #     id__in=tuition_qs.values_list('payment_status_id', flat=True).distinct()
    # )
    # account_qs = EBSOAcct.objects.filter(
    #     id__in=tuition_qs.values_list('ebso_acct_id', flat=True).distinct()
    # )

    # filter_form = TuitionFilterForm(request.GET or None)
    # filter_form.fields['application'].queryset = application_qs
    # filter_form.fields['tuition_source'].queryset = tuition_source_qs
    # filter_form.fields['status'].queryset = status_qs
    # filter_form.fields['account'].queryset = account_qs

    return render(request, 'pages/tuition/table-modal-lg.html', {
        'segment': 'Tuitions',
        'uri': 'grantees-tuitions',
        'options': get_settings(),
        # 'filter_form': filter_form,
    })


from django.urls import reverse
from ajax_datatable.views import AjaxDatatableView

class TuitionGranteeAjaxDatatableView(AjaxDatatableView):
    model = TuitionFee
    title = 'Grantees'

    initial_order = [["id", "asc"]]
    length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'All']]
    search_values_separator = '+'

    column_defs = [
        {'name': 'id', 'visible': False, 'orderable': True},
        {'name': 'updated_at', 'visible': False, 'orderable': True},
        {'name': 'grantee', 'foreign_field': 'application__profile', 'visible': True, 'title': 'Grantee', 'className': 'text-center', 'searchable': True, 'max_length': 40,},
        {'name': 'tuition_source', 'foreign_field': 'tuition_source__tuition_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
        {'name': 'mode_payment', 'foreign_field': 'mode_payment__mode', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-left', },
        {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
        {'name': 'amount', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-right', },
        {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'orderable': False, 'searchable': False, 'className': 'text-center', 'width': '175px'},
    ]

    # def get_initial_queryset(self, request=None):
    #   qs = GranteeProfile.objects.all()

    #   tuition_filters = TuitionFee.objects.filter(is_active=True)
    #   get = self.request.GET

    #   if get.get('application'):
    #       tuition_filters = tuition_filters.filter(application_id=get['application'])

    #   if get.get('tuition_source'):
    #       tuition_filters = tuition_filters.filter(tuition_source_id=get['tuition_source'])

    #   if get.get('status'):
    #       tuition_filters = tuition_filters.filter(payment_status_id=get['status'])

    #   if get.get('account'):
    #       tuition_filters = tuition_filters.filter(ebso_acct_id=get['account'])

    #   application_ids = tuition_filters.values_list('application__profile_id', flat=True).distinct()
    #   return qs.filter(id__in=application_ids).distinct()


    def customize_row(self, row, obj):

        if obj.payment_status:
            if obj.payment_status.status == 'Paid':
                row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
            elif obj.payment_status.status == 'Pending':
                row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
            else:
                row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'
            row['amount'] = f'{format_currency(obj.amount)}'

        tuition_url = reverse('grantee-tuition', kwargs={'grantee_uuid': obj.application.profile.unique_id})
        view_url = reverse('view-grantee', kwargs={'unique_id': obj.application.profile.unique_id})

        row['tools'] = (
            f'<div class="btn-group">'
            f'<a class="btn btn-sm btn-outline-secondary mb-0" href="{view_url}">'
            f'<i class="far fa-eye"></i> Details</a>'
            f'<button class="btn btn-sm btn-outline-primary mb-0" onclick="window.location.href=\'{tuition_url}\'">'
            f'<i class="fas fa-wallet"></i> Tuition</button>'
            f'</div>'
        )
        return row
    
    # def get_initial_queryset(self, request=None):
    #     qs = super().get_initial_queryset(request)
    #     qs = qs.filter(is_active=True).exclude(payment_status=PaymentStatus.objects.get(status='Paid')).order_by('-updated_at')
    #     return qs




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
        {'name': 'date_processed', 'searchable': True, 'orderable': True, 'className': 'text-center'},
        {'name': 'tuition_source', 'foreign_field': 'tuition_source__tuition_name', 'searchable': True, 'orderable': True, 'className': 'text-left'},
        {'name': 'mode_payment', 'foreign_field': 'mode_payment__mode', 'searchable': True, 'orderable': True, 'className': 'text-left'},
        {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'searchable': True, 'orderable': True, 'className': 'text-center'},
        {'name': 'or_number', 'searchable': True, 'orderable': True, 'className': 'text-center'},
        {'name': 'or_date', 'searchable': True, 'orderable': True, 'className': 'text-center'},
        {'name': 'amount', 'searchable': True, 'orderable': True, 'className': 'text-end'},
        {'name': 'remarks', 'searchable': True, 'orderable': True, 'className': 'text-left'},
        {'name': 'tools', 'title': 'Tools', 'placeholder': True, 'searchable': False, 'orderable': False, 'className': 'text-center', 'width': '175px'},
    ]

    def get_initial_queryset(self, request=None):
        qs = super().get_initial_queryset(request)
        qs = qs.filter(application__profile__unique_id=self.kwargs['grantee_uuid'], is_active=True).order_by('-created_at')
        return qs

    def customize_row(self, row, obj):
        row['date_processed'] = obj.date_processed.strftime('%d %b %Y') if obj.date_processed else 'N/A'
        row['or_date'] = obj.or_date.strftime('%d %b %Y') if obj.or_date else 'N/A'
        row['amount'] = format_currency(obj.amount)

        if obj.payment_status:
            status_text = obj.payment_status.status
            if status_text == 'Paid':
                row['payment_status'] = f'<span class="badge rounded-pill bg-success">{status_text}</span>'
            elif status_text == 'Pending':
                row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{status_text}</span>'
            else:
                row['payment_status'] = f'<span class="badge rounded-pill bg-info">{status_text}</span>'

        view_url = reverse('view-grantee-tuition', kwargs={'pk': obj.pk, 'grantee_uuid': obj.application.profile.unique_id})
        update_url = reverse('update-grantee-tuition', kwargs={'pk': obj.pk, 'grantee_uuid': obj.application.profile.unique_id})
        delete_url = reverse('delete-grantee-tuition', kwargs={'pk': obj.pk, 'grantee_uuid': obj.application.profile.unique_id})

        tools_html = (
            f'<div class="dropdown">'
            f'<button class="btn dropdown-toggle mb-0" type="button" data-bs-toggle="dropdown" aria-expanded="false">'
            f'<i class="fas fa-sliders-h"></i></button>'
            f'<ul class="dropdown-menu">'
            f'<li><a href="#" type="button" class="dropdown-item bs-modal view-data" data-form-url="{view_url}">'
            f'<i class="fas fa-eye"></i> View</a></li>'
        )

        if obj.payment_status and obj.payment_status.status != 'Paid':
            tools_html += (
                f'<li><a href="#" type="button" class="dropdown-item bs-modal update-data" data-form-url="{update_url}">'
                f'<i class="fas fa-edit"></i> Update</a></li>'
                f'<li><a href="#" type="button" class="dropdown-item bs-modal text-danger delete-data" data-form-url="{delete_url}">'
                f'<i class="fas fa-trash"></i> Delete</a></li>'
            )

        tools_html += '</ul></div>'

        row['tools'] = tools_html
        return row







class TuitionCreateView(BSModalCreateView):
    model = TuitionFee
    template_name = 'pages/tuition/form-data.html'
    form_class = EPATuitionForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['grantee_uuid'] = self.kwargs.get('grantee_uuid')
        return kwargs

    def form_valid(self, form):
        form.instance.payment_status = PaymentStatus.objects.get(status='Pending')
        form.save()
        messages.success(self.request, 'Tuition details were successfully created.')
        return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'segment': 'Tuitions',
            'mode': 'Create',
            'options': get_settings(),
        })
        return ctx

class TuitionReadView(BSModalReadView):
    model = TuitionFee
    template_name = 'pages/tuition/view-data.html'
    context_object_name = 'tuition'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'segment': 'Tuitions',
            'mode': 'Read',
            'options': get_settings(),
        })
        return ctx

class TuitionUpdateView(BSModalUpdateView):
    model = TuitionFee
    template_name = 'pages/tuition/form-data.html'
    form_class = TuitionUpdateForm

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Tuition status was successfully updated.')
        return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'segment': 'Tuitions',
            'mode': 'Update',
            'options': get_settings(),
        })
        return ctx

class TuitionDeleteView(BSModalDeleteView):
    model = TuitionFee
    template_name = 'layouts/form-data-delete.html'
    success_message = 'Tuition details were successfully deleted.'

    def form_valid(self, form):
        self.object.delete()
        return redirect('grantee-tuition', grantee_uuid=self.kwargs.get('grantee_uuid'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'segment': 'Tuitions',
            'mode': 'Delete',
            'options': get_settings(),
            'object_name': str(self.object),
        })
        return ctx