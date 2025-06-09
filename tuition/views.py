from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from django.views.generic.edit import CreateView
from django.views.generic import ListView, DetailView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse

from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import BSModalCreateView, BSModalDeleteView, BSModalUpdateView

from .models import TuitionFee
from .forms import TuitionFeeForm
from home.functions import get_settings
from application.models import Application
from django.template.loader import render_to_string

@login_required(login_url='login')
def tuition(request):
    context = {
        'segment': 'Tuition',
        'title': 'Tuition',
        'uri': 'tuition',
        'options': get_settings(),
    }
    return render(request, 'pages/tuition/tuition.html', context)

class TuitionAjaxDatatableView(AjaxDatatableView):
    model = TuitionFee
    title = 'Tuition Fee'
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
        row['tools'] = (
            '<div class="btn-group">'
            f'<a href="{reverse("update-tuition", kwargs={"unique_id": obj.unique_id})}" '
            'class="btn btn-sm btn-outline-primary mb-0">'
            '<i class="fas fa-pencil-alt"></i> Edit</a>'
            f'<a href="{reverse("view-tuition", kwargs={"unique_id": obj.unique_id})}" '
            'class="btn btn-sm btn-outline-primary mb-0">'
            '<i class="fas fa-eye"></i> View</a>'
            f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" '
            f'data-form-url="{reverse("delete-tuition", kwargs={"unique_id": obj.unique_id})}">'
            '<i class="fas fa-trash"></i> Delete</button>'
            '</div>'
        )

        row['credits'] = f"{obj.credit1 or 0} / {obj.credit2 or 0}"
        row['debits'] = f"{obj.debit1 or 0} / {obj.debit2 or 0}"
        return row

class TuitionCreateView(SuccessMessageMixin, BSModalCreateView):
    model = TuitionFee
    template_name = 'pages/tuition/create_tuition.html'
    form_class = TuitionFeeForm
    success_message = 'Tuition Fee Created Successfully!'
    success_url = reverse_lazy('tuition')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'segment': 'Tuition',
            'title': 'Tuition',
            'uri': 'tuition',
            'options': get_settings(),
        })
        return context

    def form_valid(self, form):
        form.instance.updated_by = self.request.user

        response = super().form_valid(form)

        if self.request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'form_is_valid': True, 'redirect_url': str(self.success_url)})

        return response

    def form_invalid(self, form):
        if self.request.headers.get('x-requested-with') == 'XMLHttpRequest':
            context = self.get_context_data(form=form)
            html_form = render_to_string(self.template_name, context, request=self.request)
            return JsonResponse({'form_is_valid': False, 'html_form': html_form})
        return super().form_invalid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Remove 'request' if present to avoid unexpected keyword argument error
        kwargs.pop('request', None)
        return kwargs


class TuitionDeleteView(BSModalDeleteView):
    model = TuitionFee
    template_name = 'layouts/form-data-delete.html'
    success_message = 'Tuition Fee was successfully deleted.'
    success_url = reverse_lazy('tuition')

    def get_object(self, queryset=None):
        return get_object_or_404(TuitionFee, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['segment'] = 'Tuition'
        ctx['mode'] = 'Delete'
        ctx['options'] = get_settings()
        ctx['object_name'] = str(self.object.application)
        return ctx

from django.views.generic.detail import DetailView
from django.shortcuts import get_object_or_404
from .models import TuitionFee

class TuitionDetailView(DetailView):
    model = TuitionFee
    template_name = 'pages/tuition/view_tuition.html'
    context_object_name = 'tuition'

    def get_object(self):
        return get_object_or_404(TuitionFee, unique_id=self.kwargs['unique_id'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        tuition = self.get_object()

        context.update({
            'segment': 'Tuition',
            'title': 'Tuition',
            'uri': 'tuition',
            'options': get_settings(),  # Replaces static {'theme_color': 'primary'}
        })

        context['tuition_data'] = {
            "Application": tuition.application,
            "Batch File": tuition.batch_file,
            "Mode of Payment": tuition.mode,
            "Status": tuition.status,
            "Debit 1": tuition.debit1,
            "Debit 2": tuition.debit2,
            "Credit 1": tuition.credit1,
            "Credit 2": tuition.credit2,
            "EBSO Account": tuition.account,
            "Tuition Source": tuition.tuition_source,
            "Date Processed": tuition.date_processed,
            "Payment Number": tuition.payment_number,
            "Period Covered": tuition.period_covered,
            "Actual Tuition": tuition.actual_tuition,
            "Amount": tuition.amount,
            "Amount in Words": tuition.amount_words,
            "Addressee": tuition.addressee,
            "Position": tuition.position,
            "DEMS Number": tuition.dems_number,
            "Bank Name": tuition.bank_name,
            "Account Number": tuition.acct_number,
            "OR Number": tuition.or_number,
            "OR Date": tuition.or_date,
            "Remarks": tuition.remarks,
            "Date Booked": tuition.date_booker,
            "Payment Order": tuition.payment_order,
            "Date Accountant": tuition.date_accountant,
            "DV Number": tuition.dv_number,
            "Check Number": tuition.check_number,
            "Operations Manager": tuition.opns_manager,
            "Accountant": tuition.accountant,
            "Chief": tuition.chief,
            "Is Active": tuition.is_active,
            "Updated By": tuition.updated_by,
            "Created At": tuition.created_at,
            "Updated At": tuition.updated_at,
        }

        return context



class TuitionUpdateView(SuccessMessageMixin, BSModalUpdateView):
    model = TuitionFee
    form_class = TuitionFeeForm
    template_name = 'pages/tuition/update_tuition.html'
    success_message = 'Tuition Fee record updated successfully.'
    success_url = reverse_lazy('tuition')

    def get_object(self, queryset=None):
        return get_object_or_404(TuitionFee, unique_id=self.kwargs.get('unique_id'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'segment': 'Tuition',
            'mode': 'Update',
            'title': 'Update Tuition',
            'uri': 'tuition',
            'options': get_settings(),
        })
        return context

    def form_valid(self, form):
        form.instance.updated_by = self.request.user

        response = super().form_valid(form)

        if self.request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'form_is_valid': True, 'redirect_url': str(self.success_url)})

        return response

    def form_invalid(self, form):
        if self.request.headers.get('x-requested-with') == 'XMLHttpRequest':
            context = self.get_context_data(form=form)
            html_form = render_to_string(self.template_name, context, request=self.request)
            return JsonResponse({'form_is_valid': False, 'html_form': html_form})
        return super().form_invalid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.pop('request', None) 
        return kwargs

    def get_success_message(self, cleaned_data=None):
        return self.success_message

