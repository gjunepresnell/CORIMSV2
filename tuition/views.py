from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from django.views.generic.edit import CreateView
from django.views.generic import ListView
from django.contrib.messages.views import SuccessMessageMixin

from ajax_datatable.views import AjaxDatatableView
from bootstrap_modal_forms.generic import BSModalCreateView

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
    return render(request, 'pages/tuition/tuition_table.html', context)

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
            f'<button type="button" class="update-data btn btn-sm btn-outline-primary mb-0" data-form-url="update/{row["pk"]}/">'
            '<i class="fas fa-pencil-alt"></i> Edit</button>'
            f'<button type="button" class="delete-data btn btn-sm btn-danger mb-0" data-form-url="delete/{row["pk"]}/">'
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
        self.object = form.save()
        if self.request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'form_is_valid': True})
        return super().form_valid(form)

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

