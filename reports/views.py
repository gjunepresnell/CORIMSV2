from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from home.functions import *
from home.models import *
from .forms import *
from ajax_datatable.views import AjaxDatatableView
from datetime import datetime
from django.db.models import Q, Count
import base64, os
from django.conf import settings

from django.template.loader import get_template
from django.http import HttpResponse
from xhtml2pdf import pisa
from io import BytesIO

from django.shortcuts import render, redirect

from django.urls import reverse

# Create your views here.
@login_required(login_url='login')

def list_of_grantees(request):
    filterform = ListOfGranteesFilterForm()
    template = 'pages/reports/listofgrantees.html'
    context = {
        'form': filterform,
        'segment' : 'LIST OF GRANTEES',
        'title' : 'LIST OF GRANTEES',
        'uri' : 'list-of-grantees',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class ListOfGranteesAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantee'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'searchable': True, 'className': 'text-left'},
    {'name': 'sex', 'visible': True, 'className': 'text-center' },
    {'name': 'fulladdress','title': 'Address', 'searchable': True, 'className': 'text-center'},
    {'name': 'cp_number', 'visible': True, 'className': 'text-center' },
    {'name': 'grantee_status', 'visible': True, 'className': 'text-center' },  
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    status = self.request.GET.get('grantee_status', None)
    if status:
        queryset = queryset.filter(grantee_status=status)

    sex = self.request.GET.get('sex', None)
    if sex:
        queryset = queryset.filter(sex=sex)

    region = self.request.GET.get('region', None)
    if region:
        queryset = queryset.filter(region=region)

    province = self.request.GET.get('province', None)
    if province:
        queryset = queryset.filter(province=province)

    municipality = self.request.GET.get('municipality', None)
    if municipality:
        queryset = queryset.filter(municipality=municipality)

    start_date = self.request.GET.get('start_date')
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            queryset = queryset.filter(granteestatuslogs__created_at__date__gte=start)
        except ValueError:
            pass

    end_date = self.request.GET.get('end_date')
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            queryset = queryset.filter(granteestatuslogs__created_at__date__lte=end)
        except ValueError:
            pass

    return queryset
  
  def customize_row(self, row, obj):
    row['fulladdress'] = f"{obj.house_number} {obj.street} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"

    return row
  
def list_of_grantees_report(request):
    # Retrieve query parameters
    start_date_raw = request.GET.get('start_date', None)
    end_date_raw = request.GET.get('end_date', None)
    grantee_status = request.GET.get('grantee_status', None)
    sex = request.GET.get('sex', None)
    region = request.GET.get('region', None)
    province = request.GET.get('province', None)
    municipality = request.GET.get('municipality', None)

    # Format dates
    def format_date(date_str):
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            return date_obj.strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"
        
    formatted_start_date = format_date(start_date_raw)
    formatted_end_date = format_date(end_date_raw)

    grantees = GranteeProfile.objects.all()

    # Apply filters
    if grantee_status:
        grantees = grantees.filter(grantee_status=grantee_status)
    if sex:
        grantees = grantees.filter(sex=sex)
    if region:
        grantees = grantees.filter(region=region)
    if province:
        grantees = grantees.filter(province=province)
    if municipality:
        grantees = grantees.filter(municipality=municipality)
    if start_date_raw:
        try:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            grantees = grantees.filter(granteestatuslogs__created_at__date__gte=start)
        except ValueError:
            pass
    if end_date_raw:
        try:
            end = datetime.strptime(end_date_raw, "%Y-%m-%d")
            grantees = grantees.filter(granteestatuslogs__created_at__date__lte=end)
        except ValueError:
            pass

    # Define table headers and data
    #table_headers = []
    #table_data = [table_headers]

    # Get all grantee statuses with count (0 if unused)
    all_statuse = GranteeStatus.objects.all()
    status_counts_map = (
        grantees.values('grantee_status')
        .annotate(count=Count('grantee_status'))
    )

    # Create a mapping of status ID to count
    status_count_dict = {item['grantee_status']: item['count'] for item in status_counts_map}

    # Prepare final list with status name and count (default 0)
    grantee_status_counts = [
        {
            'status': status.grantee_status,
            'count': status_count_dict.get(status.id, 0)
        }
        for status in all_statuse
    ]

    total_grantees = sum(item['count'] for item in grantee_status_counts)

    #Get App Logo AFPEBSO
    image_path_ima = os.path.join(settings.BASE_DIR, "reports/static/images", "logo_report_ebso.png")
    image_path_afp = os.path.join(settings.BASE_DIR, "reports/static/images", "logo_report_afp.png")
    try:
        with open(image_path_ima, "rb") as image_file:
            image_ima_base64 = base64.b64encode(image_file.read()).decode('utf-8')
        with open(image_path_afp, "rb") as image_file:
            image_afp_base64 = base64.b64encode(image_file.read()).decode('utf-8')
    except FileNotFoundError:
        image_ima_base64 = ""
        image_afp_base64 = ""

    context = {
        'grantees': grantees,
        'start_date': formatted_start_date,
        'end_date': formatted_end_date,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'grantee_status_counts': grantee_status_counts,
        'total_grantee_count': total_grantees, 
    }

    template = get_template('pages/reports/listofgrantees_report.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    today = datetime.now().strftime("%d %B %Y")
    if formatted_start_date != "N/A":
        filename = f"List of Grantees Report As of ({formatted_start_date} - {today}).pdf"
    else:
        filename = f"List of Grantees Report.pdf"
    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response