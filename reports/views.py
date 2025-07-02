from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from home.functions import *
from home.models import *
from application.models import *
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

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO

from django.shortcuts import render, redirect

from django.urls import reverse

# ---------------------------------------------------------------- LIST OF GRANTEES ---------------------------------------------------------------- #
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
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
    row['fulladdress'] = f"{obj.house_number.upper()} {obj.street.upper()} {obj.barangay} {obj.municipality} {obj.province} {obj.region}"

    return row

# ---------------------------------------------------------------- LIST OF GRANTEES REPORT PDF ---------------------------------------------------------------- #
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

# ---------------------------------------------------------------- GRANTEES SUMMARY REPORT ---------------------------------------------------------------- #
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def grantees_summary(request):
    filterform = ListOfGranteesFilterForm()
    template = 'pages/reports/granteessummary.html'
    context = {
        'form': filterform,
        'segment' : 'GRANTEES SUMMARY',
        'title' : 'GRANTEES SUMMARY',
        'uri' : 'grantees-summary',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class GranteesSummaryAjaxDatatableView(AjaxDatatableView):
  model = GranteeProfile
  title = 'Grantee'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'searchable': True, 'className': 'text-left'},
    {'name': 'sex', 'visible': True, 'className': 'text-center' },
    {'name': 'birthdate','title': 'Birthdate', 'searchable': True, 'className': 'text-center'},
    {'name': 'cp_number', 'visible': True, 'className': 'text-center' },
    {'name': 'grantee_status', 'visible': True, 'className': 'text-center' },
    {'name': 'fulladdress','title': 'Address', 'searchable': True, 'className': 'text-center'}, 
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

    mil_status = self.request.GET.get('mil_status', None)
    if mil_status:
        queryset = queryset.filter(grantee_afpcaa__afpcaa_mil_status__id=mil_status)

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
    row['fulladdress'] = f"{obj.house_number.upper()}, {obj.street.upper()}, {obj.barangay}, {obj.municipality}, {obj.province}, {obj.region}"
    row['birthdate'] = obj.dob.strftime('%d %B %Y')

    return row
  
# ---------------------------------------------------------------- GRANTEES SUMMARY REPORT PDF ---------------------------------------------------------------- #
def grantees_summary_report(request):
    # Retrieve report template
    report_template = request.GET.get('report_template', None)
    # Retrieve query parameters
    start_date_raw = request.GET.get('start_date', None)
    end_date_raw = request.GET.get('end_date', None)
    grantee_status = request.GET.get('grantee_status', None)
    sex = request.GET.get('sex', None)
    region = request.GET.get('region', None)
    province = request.GET.get('province', None)
    municipality = request.GET.get('municipality', None)
    mil_status = request.GET.get('mil_status', None)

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
    all_mil_statuses = MilStatus.objects.all()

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
    if mil_status:
        queryset = queryset.filter(grantee_afpcaa__afpcaa_mil_status__id=mil_status)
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

    # Get all grantee statuses with count (0 if unused)
    all_statuse = GranteeStatus.objects.all()
    status_counts_map = (
        grantees.values('grantee_status')
        .annotate(count=Count('grantee_status'))
    )

    # Get counts of grantees per military status
    mil_status_counts_map = (
        grantees.values('grantee_afpcaa__afpcaa_mil_status')
        .annotate(count=Count('id'))
    )

    # Create a mapping of status ID to count
    status_count_dict = {item['grantee_status']: item['count'] for item in status_counts_map}

    # Map mil status ID to count
    mil_status_count_dict = {
        item['grantee_afpcaa__afpcaa_mil_status']: item['count']
        for item in mil_status_counts_map
    }

    # Prepare final list with status name and count (default 0)
    grantee_status_counts = [
        {
            'status': status.grantee_status,
            'count': status_count_dict.get(status.id, 0)
        }
        for status in all_statuse
    ]

    military_status_counts = [
        {
            'status': status.mil_status,
            'count': mil_status_count_dict.get(status.id, 0)
        }
        for status in all_mil_statuses
    ]

    total_grantees = sum(item['count'] for item in grantee_status_counts)
    total_military_status_count = sum(item['count'] for item in military_status_counts)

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
    
    # Generate pie chart
    if report_template == "Grantees by Military Status":
        breakdown_data = [
            (item['status'], item['count']) for item in military_status_counts if item['count'] > 0
        ]
        total_count = total_military_status_count
    else:
        breakdown_data = [
            (item['status'], item['count']) for item in grantee_status_counts if item['count'] > 0
        ]
        total_count = total_grantees

    # Unpack labels and counts
    labels_only = [label for label, count in breakdown_data]
    counts_only = [count for label, count in breakdown_data]

    labels = labels_only
    counts = counts_only

    # Slice labels showing count, not percentage
    def make_autopct(values):
        def my_autopct(pct):
            total = sum(values)
            val = int(round(pct * total / 100.0))
            return f'{val}'
        return my_autopct
    
    # Plot
    plt.figure(figsize=(4, 4))
    fig, ax = plt.subplots(figsize=(4, 4))
    wedges, texts, autotexts = ax.pie(
        counts,
        labels=None,
        # colors=colors[:len(counts)],
        autopct=make_autopct(counts),
        startangle=90,
        textprops={'fontsize': 9}
    )

    ax.set_title("NUMBER OF GRANTEES", fontsize=12)

    # Legend below chart
    ax.legend(wedges, labels, loc='lower center', bbox_to_anchor=(0.5, -0.2),
            fontsize=8, ncol=5, frameon=False)

    ax.axis('equal')  # Circle Shape

    # Save to BytesIO
    buffer = BytesIO()
    plt.tight_layout()
    plt.savefig(buffer, format='png', bbox_inches='tight')
    plt.close()
    buffer.seek(0)
    chart_base64 = base64.b64encode(buffer.read()).decode('utf-8')

    context = {
        'grantees': grantees,
        'start_date': formatted_start_date,
        'end_date': formatted_end_date,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'grantee_status_counts': grantee_status_counts,
        'total_grantee_count': total_grantees,
        'military_status_counts': military_status_counts,
        'total_military_status_count': total_military_status_count,
        'chart_base64': chart_base64,
    }

    if report_template == "Grantees by Military Status":
        template = get_template('pages/reports/grantees_summary_mil_status_report.html')
    else:
        template = get_template('pages/reports/grantees_summary_status_report.html')
    
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    today = datetime.now().strftime("%d %B %Y")
    if formatted_start_date != "N/A":
        if report_template == 'Grantees by Military Status':
            filename = f"Grantees by Military Status As of ({formatted_start_date} - {today}).pdf"
        else:
            filename = f"Grantees by Status As of ({formatted_start_date} - {today}).pdf"
    else:
        if report_template == 'Grantees by Military Status':
            filename = f"Grantees by Military Status.pdf"
        else:
            filename = f"Grantees by Status.pdf"

    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

# ---------------------------------------------------------------- APPLICATION SUMMARY ---------------------------------------------------------------- #
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def application_summary(request):
    filterform = ApplicationSummaryFilterForm()
    template = 'pages/reports/application_summary.html'
    context = {
        'form': filterform,
        'segment' : 'APPLICATION SUMMARY',
        'title' : 'APPLICATION SUMMARY',
        'uri' : 'application-summary',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class ApplicationSummaryAjaxDatatableView(AjaxDatatableView):
  model = Application
  title = 'Application'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'searchable': True, 'className': 'text-left'},
    {'name': 'program', 'visible': True, 'title': 'Program', 'width': '250px', 'className': 'text-center' },
    {'name': 'grantee_status', 'visible': True, 'title': 'Grantee Status', 'className': 'text-center' },
    {'name': 'educational_level', 'visible': True, 'title': 'Educational Level', 'className': 'text-center' },
    {'name': 'year_level', 'visible': True, 'title': 'Year Level', 'className': 'text-center' },
    {'name': 'school', 'visible': True, 'title': 'School', 'className': 'text-center' },
    # {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFPCAA', 'width': '250px', 'className': 'text-center' },
    # {'name': 'military_status', 'visible': True, 'title': 'Military Status', 'className': 'text-center' },
    {'name': 'application_status', 'visible': True, 'title': 'Application Status', 'className': 'text-center' },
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
    row['fullname'] = str(obj.profile)

    profile = obj.profile
    # afpcaa = profile.grantee_afpcaa
    # row['grantee_afpcaa'] = str(afpcaa) if afpcaa else "N/A"

    row['program'] = obj.program.program_name if obj.program else "N/A"

    # Latest GranteeStatus from GranteeStatusLogs
    latest_log = profile.granteestatuslogs_set.order_by('-created_at').first()
    row['grantee_status'] = str(latest_log.grantee_status) if latest_log else "N/A"

    # row['military_status'] = afpcaa.afpcaa_mil_status.mil_status if afpcaa and afpcaa.afpcaa_mil_status else "N/A"

    row['educational_level'] = obj.educ_level.educ_level if obj.educ_level else "N/A"

    row['year_level'] = obj.educyr_level if obj.educyr_level else "N/A"

    row['school'] = str(obj.app_school) if obj.app_school else "N/A"

    row['application_status'] = str(obj.status) if obj.status else "N/A"

    return row
