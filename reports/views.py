from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from home.functions import *
from home.models import *
from stipend.models import *
from tuition.models import *
from application.models import *
from .forms import *
from ajax_datatable.views import AjaxDatatableView
from datetime import datetime, time
from django.utils import timezone
from django.db.models import Q, Count, Sum
import base64, os
from django.conf import settings

from django.db.models import OuterRef, Subquery, DateTimeField, F, Q
from django.db.models.functions import Cast
import re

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

import openpyxl
from openpyxl.styles import Font, Alignment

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

    # Subquery to get the latest log per grantee
    latest_log_subquery = GranteeStatusLogs.objects.filter(
        grantee=OuterRef('pk')
    ).order_by('-created_at').values('created_at')[:1]

    # Annotate grantee with latest status log's created_at
    queryset = queryset.annotate(
        latest_status_created_at=Subquery(latest_log_subquery, output_field=DateTimeField())
    )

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
    end_date = self.request.GET.get('end_date')

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            start = timezone.make_aware(datetime.combine(start, time.min))  # 00:00:00

            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = timezone.make_aware(datetime.combine(end, time.max))  # 23:59:59.999999

            queryset = queryset.filter(latest_status_created_at__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            start = timezone.make_aware(datetime.combine(start, time.min))
            end = timezone.make_aware(datetime.combine(start, time.max))
            queryset = queryset.filter(latest_status_created_at__range=(start, end))  # exact day match

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = timezone.make_aware(datetime.combine(end, time.max))
            queryset = queryset.filter(latest_status_created_at__lte=end)

    except ValueError:
        pass

    return queryset.distinct()
  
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

    # Annotate with latest status log's created_at
    latest_log_subquery = GranteeStatusLogs.objects.filter(
        grantee=OuterRef('pk')
    ).order_by('-created_at').values('created_at')[:1]

    grantees = grantees.annotate(
        latest_status_created_at=Subquery(latest_log_subquery, output_field=DateTimeField())
    )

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

    try:
        if start_date_raw and end_date_raw:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            start = timezone.make_aware(datetime.combine(start, time.min))  # 00:00:00

            end = datetime.strptime(end_date_raw, "%Y-%m-%d")
            end = timezone.make_aware(datetime.combine(end, time.max))  # 23:59:59.999999

            grantees = grantees.filter(latest_status_created_at__range=(start, end))
            # grantees = grantees.filter(granteestatuslogs__created_at__range=(start, end))

        elif start_date_raw:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            start = timezone.make_aware(datetime.combine(start, time.min))
            end = timezone.make_aware(datetime.combine(start, time.max))
            grantees = grantees.filter(latest_status_created_at__range=(start, end))
            # grantees = grantees.filter(granteestatuslogs__created_at__range=(start, end))

        elif end_date_raw:
            end = datetime.strptime(end_date_raw, "%Y-%m-%d")
            end = timezone.make_aware(datetime.combine(end, time.max))
            grantees = grantees.filter(latest_status_created_at__lte=end)
            # grantees = grantees.filter(granteestatuslogs__created_at__lte=end)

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

    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"List of Grantees Report As of ({formatted_start_date} - {formatted_end_date}).pdf"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"List of Grantees Report As of ({formatted_start_date}).pdf"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"List of Grantees Report As of ({formatted_end_date}).pdf"
    else:
        filename = "List of Grantees Report.pdf"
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

    # Subquery to get the latest log per grantee
    latest_log_subquery = GranteeStatusLogs.objects.filter(
        grantee=OuterRef('pk')
    ).order_by('-created_at').values('created_at')[:1]

    # Annotate grantee with latest status log's created_at
    queryset = queryset.annotate(
        latest_status_created_at=Subquery(latest_log_subquery, output_field=DateTimeField())
    )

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
    end_date = self.request.GET.get('end_date')

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            queryset = queryset.filter(latest_status_created_at__date__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            queryset = queryset.filter(latest_status_created_at__date=start)  # Exact date match

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            queryset = queryset.filter(latest_status_created_at__date__lte=end)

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

    # Subquery: get latest status log's created_at per grantee
    latest_log_subquery = GranteeStatusLogs.objects.filter(
        grantee=OuterRef('pk')
    ).order_by('-created_at').values('created_at')[:1]

    grantees = grantees.annotate(
        latest_status_created_at=Subquery(latest_log_subquery, output_field=DateTimeField())
    )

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
    
    if start_date_raw and end_date_raw:
        try:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d").date()
            end = datetime.strptime(end_date_raw, "%Y-%m-%d").date()
            grantees = grantees.filter(latest_status_created_at__date__range=(start, end))
        except ValueError:
            pass

    elif start_date_raw:
        try:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d").date()
            grantees = grantees.filter(latest_status_created_at__date=start)
        except ValueError:
            pass

    elif end_date_raw:
        try:
            end = datetime.strptime(end_date_raw, "%Y-%m-%d").date()
            grantees = grantees.filter(latest_status_created_at__date__lte=end)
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

    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        if report_template == 'Grantees by Military Status':
            filename = f"Grantees by Military Status As of ({formatted_start_date} - {formatted_end_date}).pdf"
        else:
            filename = f"Grantees by Status As of ({formatted_start_date} - {formatted_end_date}).pdf"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        if report_template == 'Grantees by Military Status':
            filename = f"Grantees by Military Status As of ({formatted_start_date}).pdf"
        else:
            filename = f"Grantees by Status As of ({formatted_start_date}).pdf"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        if report_template == 'Grantees by Military Status':
            filename = f"Grantees by Military Status As of ({formatted_end_date}).pdf"
        else:
            filename = f"Grantees by Status As of ({formatted_end_date}).pdf"
    else:
        if report_template == 'Grantees by Military Status':
            filename = "Grantees by Military Status.pdf"
        else:
            filename = "Grantees by Status.pdf"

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
    {'name': 'educational_level', 'visible': True, 'title': 'Educational Year Level', 'className': 'text-center' },
    {'name': 'course', 'visible': True, 'title': 'Course', 'className': 'text-center' },
    #{'name': 'year_level', 'visible': True, 'title': 'Year Level', 'className': 'text-center' },
    {'name': 'school', 'visible': True, 'title': 'School', 'className': 'text-center' },
    # {'name': 'grantee_afpcaa', 'visible': True, 'title': 'AFPCAA', 'width': '250px', 'className': 'text-center' },
    # {'name': 'military_status', 'visible': True, 'title': 'Military Status', 'className': 'text-center' },
    {'name': 'date_applied', 'visible': True, 'title': 'Date Applied', 'className': 'text-center' },
    {'name': 'date_approved', 'visible': True, 'title': 'Date Approved', 'className': 'text-center' },
    {'name': 'application_status', 'visible': True, 'title': 'Application Status', 'className': 'text-center' },
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    grantee = self.request.GET.get('grantee', None)
    if grantee:
        queryset = queryset.filter(profile_id=grantee)

    school = self.request.GET.get('school', None)
    if school:
        queryset = queryset.filter(app_school_id=school)

    program = self.request.GET.get('program', None)
    if program:
        queryset = queryset.filter(program_id=program)

    course = self.request.GET.get('course', None)
    if course:
        queryset = queryset.filter(course=course)

    educyr_level = self.request.GET.get('educyr_level', None)
    if educyr_level:
        queryset = queryset.filter(educyr_level=educyr_level)

    app_status = self.request.GET.get('status', None)
    if app_status:
        queryset = queryset.filter(status_id=app_status)

    date_applied = self.request.GET.get('date_applied')
    if date_applied:
        try:
            formatted_date_applied = datetime.strptime(date_applied, "%Y-%m-%d")
            queryset = queryset.filter(date_applied=formatted_date_applied)
        except ValueError:
            pass

    date_approved = self.request.GET.get('date_approved')
    if date_approved:
        try:
            formatted_date_approved = datetime.strptime(date_approved, "%Y-%m-%d")
            queryset = queryset.filter(date_approved=formatted_date_approved)
        except ValueError:
            pass
    
    start_date_raw = self.request.GET.get('start_date_approved', None)
    end_date_raw = self.request.GET.get('end_date_approved', None)

    try:
        if start_date_raw and end_date_raw:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            end = datetime.strptime(end_date_raw, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(date_approved__range=(start, end))

        elif start_date_raw:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            end = start.replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(date_approved__range=(start, end))  # Exact match for one day

        elif end_date_raw:
            end = datetime.strptime(end_date_raw, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(date_approved__lte=end)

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

    # Combine educational_level and year_level
    educ_level = obj.educ_level.educ_level if obj.educ_level else "N/A"
    year_level = obj.educyr_level if obj.educyr_level else "N/A"
    row['educational_level'] = f"{educ_level} - {year_level}" if educ_level != "N/A" or year_level != "N/A" else "N/A"

    row['school'] = str(obj.app_school) if obj.app_school else "N/A"

    row['application_status'] = str(obj.status) if obj.status else "N/A"

    row['date_applied'] = obj.date_applied.strftime('%d %B %Y')
    row['date_approved'] = obj.date_approved.strftime('%d %B %Y')

    return row

#---------------------------------------------------------------- APPLICATION SUMMARY REPORT PDF ---------------------------------------------------------------- #
def application_summary_report(request):
    # Retrieve query parameters
    granteeId = request.GET.get('grantee', None)
    school = request.GET.get('school', None)
    program = request.GET.get('program', None)
    course = request.GET.get('course', None)
    educ_level = request.GET.get('educ_level', None)
    educyr_level = request.GET.get('educyr_level', None)
    app_status = request.GET.get('status', None)
    date_applied = request.GET.get('date_applied', None)
    date_approved = request.GET.get('date_approved', None)
    start_date_approved = request.GET.get('start_date_approved', None)
    end_date_approved = request.GET.get('end_date_approved', None)

    # Format dates
    def format_date(date_str):
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            return date_obj.strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"
        
    formatted_start_date = format_date(start_date_approved)
    formatted_end_date = format_date(end_date_approved)

    application = Application.objects.all()

    # Apply filters
    if granteeId:
        application = application.filter(profile_id=granteeId)
    if school:
        application = application.filter(app_school_id=school)
    if program:
        application = application.filter(program_id=program)
    if course:
        application = application.filter(course=course)
    if educ_level:
        application = application.filter(educ_level_id=educ_level)
    if educyr_level:
        application = application.filter(educyr_level=educyr_level)
    if app_status:
        application = application.filter(status_id=app_status)
    if date_applied:
        try:
            applied = datetime.strptime(date_applied, "%Y-%m-%d")
            application = application.filter(date_applied=applied)
        except ValueError:
            pass
    if date_approved:
        try:
            approved = datetime.strptime(date_approved, "%Y-%m-%d")
            application = application.filter(date_approved=approved)
        except ValueError:
            pass

    if start_date_approved or end_date_approved:
        try:
            if start_date_approved and end_date_approved:
                start = datetime.strptime(start_date_approved, "%Y-%m-%d")
                end = datetime.strptime(end_date_approved, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
                application = application.filter(date_approved__range=(start, end))

            elif start_date_approved:
                start = datetime.strptime(start_date_approved, "%Y-%m-%d")
                end = start.replace(hour=23, minute=59, second=59)
                application = application.filter(date_approved__range=(start, end))  # Exact date match

            elif end_date_approved:
                end = datetime.strptime(end_date_approved, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
                application = application.filter(date_approved__lte=end)

        except ValueError:
            pass

    # Build application data with required fields
    application_data = []
    for app in application:
        profile = app.profile
        afpcaa = profile.grantee_afpcaa

        application_data.append({
            'fullname': profile.fullname,
            'grantee_afpcaa': str(afpcaa) if afpcaa else 'N/A',
            'military_status': afpcaa.afpcaa_mil_status if afpcaa and afpcaa.afpcaa_mil_status else 'N/A',
            'program': app.program.program_name if app.program else 'N/A',
            'grantee_status': profile.grantee_status.grantee_status if profile.grantee_status else 'N/A',
            'educ_level': app.educ_level.educ_level if app.educ_level else 'N/A',
            'educyr_level': app.educyr_level if app.educyr_level else 'N/A',
            'school': app.app_school.school_list if app.app_school else 'N/A',
            'application_status': app.status.app_status if app.status else 'N/A',
        })

    # Get "New Grantee" applications grouped by program
    new_grantee_program_counts = application.filter(
        profile__grantee_status__grantee_status='New Grantee'
    ).values(
        'program__program_name'
    ).annotate(
        count=Count('id')
    ).order_by('program__program_name')

    # Group Continuing Grantees by program
    continuing_grantee_program_counts = application.filter(
        profile__grantee_status__grantee_status='Continuing Grantee'
    ).values(
        'program__program_name'
    ).annotate(
        count=Count('id')
    ).order_by('program__program_name')

    # Group Disconnected/Terminated Grantees by program
    terminated_grantee_program_counts = application.filter(
        profile__grantee_status__grantee_status='Disconnected/ Terminated'
    ).values(
        'program__program_name'
    ).annotate(
        count=Count('id')
    ).order_by('program__program_name')

    # TOTALS
    total_new_grantees = sum(item['count'] for item in new_grantee_program_counts)
    total_continuing_grantees = sum(item['count'] for item in continuing_grantee_program_counts)
    total_terminated_grantees = sum(item['count'] for item in terminated_grantee_program_counts)

     #------------TABLES------------------------------------------------------------------#
    tables = [
        {
            'title': 'NEW GRANTEE',
            'bg_color': '#add8e6',
            'data': new_grantee_program_counts,
            'total': total_new_grantees,
            'fallback': 'No New Grantees found.'
        },
        {
            'title': 'CONTINUING GRANTEE',
            'bg_color': '#90ee90',
            'data': continuing_grantee_program_counts,
            'total': total_continuing_grantees,
            'fallback': 'No Continuing Grantees found.'
        },
        {
            'title': 'DISCONNECTED/ TERMINATED GRANTEE',
            'bg_color': '#ff9999',
            'data': terminated_grantee_program_counts,
            'total': total_terminated_grantees,
            'fallback': 'No Disconnected/ Terminated grantees found.'
        },
    ]

    # ✅ Sort the tables by total count (highest first)
    tables.sort(key=lambda x: x['total'], reverse=True)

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
        'application': application_data,
        'start_date': formatted_start_date,
        'end_date': formatted_end_date,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,

        'grantee_tables': tables,
    }

    template = get_template('pages/reports/application_summary_report.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    today = datetime.now().strftime("%d %B %Y")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Application Summary Report As of ({formatted_start_date} - {formatted_end_date}).pdf"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"Application Summary Report As of ({formatted_start_date}).pdf"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"Application Summary Report As of ({formatted_end_date}).pdf"
    else:
        filename = "Application Summary Report.pdf"
    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

# ---------------------------------------------------------------- PARTNER SCHOOLS ---------------------------------------------------------------- #
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def partner_schools(request):
    filterform = PartnerSchoolsFilterForm()
    template = 'pages/reports/partner_schools.html'
    context = {
        'form': filterform,
        'segment' : 'PARTNER SCHOOLS',
        'title' : 'PARTNER SCHOOLS',
        'uri' : 'partner-schools',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class PartnerSchoolsAjaxDatatableView(AjaxDatatableView):
  model = SchoolList
  title = 'Partner Schools'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'school_list', 'visible': True, },
    {'name': 'school_address', 'visible': True, },
    {'name': 'school_category', 'visible': True, 'className': 'text-center' }, 
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    school_category = self.request.GET.get('school_category', None)

    if school_category:
        queryset = queryset.filter(school_category=school_category)

    return queryset
  
  def customize_row(self, row, obj):

    return row
  
# ---------------------------------------------------------------- PARTNER SCHOOLS REPORT PDF ---------------------------------------------------------------- #
def partner_schools_report(request):
    # Retrieve query parameters
    school_category = request.GET.get('school_category', None)

    school = SchoolList.objects.all()

    # Apply filters
    if school_category:
        school = school.filter(school_category=school_category)
    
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
        'school': school,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64, 
    }

    template = get_template('pages/reports/partner_schools_report.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    filename = f"Partner Schools.pdf"
    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

#------------------------------------------------------------------STIPEND SUMMARY------------------------------------------------------------------#
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def stipend_summary(request):
    filterform = StipendSummaryFilterForm()
    template = 'pages/reports/stipend_summary.html'
    context = {
        'form': filterform,
        'segment' : 'STIPEND SUMMARY',
        'title' : 'STIPEND SUMMARY',
        'uri' : 'stipend-summery',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class StipendSummaryAjaxDatatableView(AjaxDatatableView):
  model = Stipend
  title = 'Stipend'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'searchable': True, 'className': 'text-left'},
    {'name': 'stipend_source', 'foreign_field': 'stipend_source__stipend_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'bank_name', 'visible': True, 'title': 'Bank Name', 'searchable': True, 'className': 'text-center'},
    {'name': 'account_number', 'visible': True, 'title': 'Account Number', 'searchable': True, 'className': 'text-center'},
    {'name': 'or_date', 'visible': True, 'title': 'OR Date', 'searchable': True, 'className': 'text-center'},
    {'name': 'amount', 'visible': True, 'title': 'Amount', 'searchable': True, 'className': 'text-center'},
    {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'title': 'Status', 'searchable': True, 'visible': True, 'className': 'text-center', },
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    stipend_status = self.request.GET.get('stipend_status', None)
    if stipend_status:
        queryset = queryset.filter(payment_status_id__id=stipend_status)

    stipend_source = self.request.GET.get('stipend_source', None)
    if stipend_source:
        queryset = queryset.filter(stipend_source_id__id=stipend_source)

    start_date = self.request.GET.get('start_date', None)
    end_date = self.request.GET.get('end_date', None)

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = start.replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__range=(start, end))  # Exact date match

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__lte=end)

    except ValueError:
        pass

    # ADDITIONAL FILTERS
    # Filter by grantee (GranteeProfile primary key)
    grantee = self.request.GET.get('grantee', None)
    if grantee:
        queryset = queryset.filter(application__profile_id=grantee)

    # Filter by program
    program = self.request.GET.get('program', None)
    if program:
        queryset = queryset.filter(application__program_id=program)

    # Filter by school
    school = self.request.GET.get('school', None)
    if school:
        queryset = queryset.filter(application__app_school_id=school)

    # Filter by education year level (string match)
    educyr_level = self.request.GET.get('educyr_level', None)
    if educyr_level:
        queryset = queryset.filter(application__educyr_level=educyr_level)

    return queryset
  
  def customize_row(self, row, obj):
    row['fullname'] = f'{obj.application.profile}'
    row['bank_name'] = obj.bank_name or 'N/A'
    row['account_number'] = obj.acct_number or 'N/A'
    row['or_date'] = obj.or_date.strftime('%d %B %Y') if obj.or_date else 'N/A'
    row['amount'] = f'{format_currency(obj.amount)}'
    if obj.payment_status:
      if obj.payment_status.status == 'Paid':
        row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
      elif obj.payment_status.status == 'Pending':
        row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
      else:
        row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'

    return row
  
# ---------------------------------------------------------------- STIPEND SUMMARY REPORT REPORT PDF ---------------------------------------------------------------- #
def stipend_summary_report(request):
    # Retrieve query parameters
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)
    stipend_status = request.GET.get('stipend_status', None)
    stipend_source = request.GET.get('stipend_source', None)
    grantee = request.GET.get('grantee')
    program = request.GET.get('program')
    school = request.GET.get('school')
    educyr_level = request.GET.get('educyr_level')

    # Format dates
    def format_date(date_str):
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            return date_obj.strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"
        
    formatted_start_date = format_date(start_date)
    formatted_end_date = format_date(end_date)

    # Currency formatter
    def format_currency(value):
        try:
            return f"{float(value):,.2f}"
        except (ValueError, TypeError):
            return "0.00"

    stipend = Stipend.objects.select_related(
        'application', 'application__profile', 'application__program',
        'application__app_school', 'application__educ_level'
    ).all()

    # Apply filters
    if stipend_status:
        stipend = stipend.filter(payment_status_id__id=stipend_status)

    if stipend_source:
        stipend = stipend.filter(stipend_source_id__id=stipend_source)

    # New filters
    if grantee:
        stipend = stipend.filter(application__profile_id=grantee)

    if program:
        stipend = stipend.filter(application__program_id=program)

    if school:
        stipend = stipend.filter(application__app_school_id=school)

    if educyr_level:
        stipend = stipend.filter(application__educyr_level=educyr_level)

    # Date filters
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            stipend = stipend.filter(or_date__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = start.replace(hour=23, minute=59, second=59)
            stipend = stipend.filter(or_date__range=(start, end))  # Match exact date

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            stipend = stipend.filter(or_date__lte=end)

    except ValueError:
        pass

    # Add formatted amount
    for obj in stipend:
        obj.formatted_amount = format_currency(obj.amount)

    # Count stipend per status and sum their amounts
    status_summary = stipend.values('payment_status__status').annotate(
        total_grantees=Count('id'),
        total_amount=Sum('amount')
    )

    status_counts = {}
    status_amounts = {}
    grand_total_amount = 0
    total_count = 0

    for entry in status_summary:
        status = entry.get('payment_status__status') or 'Unspecified'
        count = entry.get('total_grantees') or 0
        amount = entry.get('total_amount') or 0.00

        status_counts[status] = count
        status_amounts[status] = f"{float(amount):,.2f}"  # ensure formatting
        total_count += count
        grand_total_amount += amount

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
        'stipend': stipend,
        'start_date': formatted_start_date,
        'end_date': formatted_end_date,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'status_counts': status_counts,
        'status_amounts': status_amounts,
        'total_count': total_count,
        'grand_total_amount': f"{float(grand_total_amount):,.2f}",
    }

    template = get_template('pages/reports/stipend_summary_report.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    today = datetime.now().strftime("%d %B %Y")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Stipend Summary Report As of ({formatted_start_date} - {formatted_end_date}).pdf"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"Stipend Summary Report As of ({formatted_start_date}).pdf"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"Stipend Summary Report As of ({formatted_end_date}).pdf"
    else:
        filename = "Stipend Summary Report.pdf"
    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

#------------------------------------------------------------------TUITION SUMMARY------------------------------------------------------------------#
@login_required(login_url='login')
#@allowed_users(allowed_groups=['System Administrator','Admin','Secretariat'])
def tuition_summary(request):
    filterform = TuitionSummaryFilterForm()
    template = 'pages/reports/tuition_summary.html'
    context = {
        'form': filterform,
        'segment' : 'TUITION SUMMARY',
        'title' : 'TUITION SUMMARY',
        'uri' : 'tuition-summery',
        'options': get_settings(),
        
    }
    return render(request, template, context)

class TuitionSummaryAjaxDatatableView(AjaxDatatableView):
  model = TuitionFee
  title = 'Tuition Fee'
  
  initial_order = [["id", "asc"], ]
  length_menu = [[10, 20, 50, 100, -1], [10, 20, 50, 100, 'all']]
  search_values_separator = '+'

  column_defs = [
    {'name': 'id', 'visible': False, 'orderable': True},
    {'name': 'fullname', 'visible': True, 'title': 'Full Name', 'searchable': True, 'className': 'text-left'},
    {'name': 'tuition_source', 'foreign_field': 'tuition_source__tuition_name', 'searchable': True, 'orderable': True, 'visible': True, 'className': 'text-center', },
    {'name': 'bank_name', 'visible': True, 'title': 'Bank Name', 'searchable': True, 'className': 'text-center'},
    {'name': 'account_number', 'visible': True, 'title': 'Account Number', 'searchable': True, 'className': 'text-center'},
    {'name': 'or_date', 'visible': True, 'title': 'OR Date', 'searchable': True, 'className': 'text-center'},
    {'name': 'amount', 'visible': True, 'title': 'Amount', 'searchable': True, 'className': 'text-center'},
    {'name': 'payment_status', 'foreign_field': 'payment_status__status', 'title': 'Status', 'searchable': True, 'visible': True, 'className': 'text-center', },
  ]
  
  def get_initial_queryset(self, request=None):
    queryset = super().get_initial_queryset(request)

    tuition_status = self.request.GET.get('tuition_status', None)
    if tuition_status:
        queryset = queryset.filter(payment_status_id__id=tuition_status)

    tuition_source = self.request.GET.get('tuition_source', None)
    if tuition_source:
        queryset = queryset.filter(tuition_source_id__id=tuition_source)

    start_date = self.request.GET.get('start_date', None)
    end_date = self.request.GET.get('end_date', None)

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = start.replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__range=(start, end))  # Exact date match

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(or_date__lte=end)

    except ValueError:
        pass

    # ADDITIONAL FILTERS
    # Filter by grantee (GranteeProfile primary key)
    grantee = self.request.GET.get('grantee', None)
    if grantee:
        queryset = queryset.filter(application__profile_id=grantee)

    # Filter by program
    program = self.request.GET.get('program', None)
    if program:
        queryset = queryset.filter(application__program_id=program)

    # Filter by school
    school = self.request.GET.get('school', None)
    if school:
        queryset = queryset.filter(application__app_school_id=school)

    # Filter by education year level (string match)
    educyr_level = self.request.GET.get('educyr_level', None)
    if educyr_level:
        queryset = queryset.filter(application__educyr_level=educyr_level)

    return queryset
  
  def customize_row(self, row, obj):
    row['fullname'] = f'{obj.application.profile}'
    row['bank_name'] = obj.bank_name or 'N/A'
    row['account_number'] = obj.acct_number or 'N/A'
    row['or_date'] = obj.or_date.strftime('%d %B %Y') if obj.or_date else 'N/A'
    row['amount'] = f'{format_currency(obj.amount)}'
    if obj.payment_status:
      if obj.payment_status.status == 'Paid':
        row['payment_status'] = f'<span class="badge rounded-pill bg-success">{obj.payment_status.status}</span>'
      elif obj.payment_status.status == 'Pending':
        row['payment_status'] = f'<span class="badge rounded-pill bg-warning">{obj.payment_status.status}</span>'
      else:
        row['payment_status'] = f'<span class="badge rounded-pill bg-info">{obj.payment_status.status}</span>'

    return row
  
# ---------------------------------------------------------------- TUITION SUMMARY REPORT REPORT PDF ---------------------------------------------------------------- #
def tuition_summary_report(request):
    # Retrieve query parameters
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)
    tuition_status = request.GET.get('tuition_status', None)
    tuition_source = request.GET.get('tuition_source', None)
    # New filters
    grantee = request.GET.get('grantee', None)
    program = request.GET.get('program', None)
    school = request.GET.get('school', None)
    educyr_level = request.GET.get('educyr_level', None)

    # Format dates
    def format_date(date_str):
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            return date_obj.strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"
        
    formatted_start_date = format_date(start_date)
    formatted_end_date = format_date(end_date)

    # Currency formatter
    def format_currency(value):
        try:
            return f"{float(value):,.2f}"
        except (ValueError, TypeError):
            return "0.00"

    tuition = TuitionFee.objects.select_related(
        'application', 'application__profile', 'application__program',
        'application__app_school', 'application__educ_level'
    ).all()

    # Apply filters
    if tuition_status:
        tuition = tuition.filter(payment_status_id__id=tuition_status)

    if tuition_source:
        tuition = tuition.filter(tuition_source_id__id=tuition_source)

    # Apply additional filters
    if grantee:
        tuition = tuition.filter(application__profile_id=grantee)

    if program:
        tuition = tuition.filter(application__program_id=program)

    if school:
        tuition = tuition.filter(application__app_school_id=school)

    if educyr_level:
        tuition = tuition.filter(application__educyr_level=educyr_level)
    
    # Date filters
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)

    try:
        if start_date and end_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            tuition = tuition.filter(or_date__range=(start, end))

        elif start_date:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = start.replace(hour=23, minute=59, second=59)
            tuition = tuition.filter(or_date__range=(start, end))  # Match exact date

        elif end_date:
            end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            tuition = tuition.filter(or_date__lte=end)

    except ValueError:
        pass

    # Add formatted amount
    for obj in tuition:
        obj.formatted_amount = format_currency(obj.amount)

    # Count stipend per status and sum their amounts
    status_summary = tuition.values('payment_status__status').annotate(
        total_grantees=Count('id'),
        total_amount=Sum('amount')
    )

    status_counts = {}
    status_amounts = {}
    grand_total_amount = 0
    total_count = 0

    for entry in status_summary:
        status = entry.get('payment_status__status') or 'Unspecified'
        count = entry.get('total_grantees') or 0
        amount = entry.get('total_amount') or 0.00

        status_counts[status] = count
        status_amounts[status] = f"{float(amount):,.2f}"  # ensure formatting
        total_count += count
        grand_total_amount += amount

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
        'tuition': tuition,
        'start_date': formatted_start_date,
        'end_date': formatted_end_date,
        'image_ima_base64': image_ima_base64,
        'image_afp_base64': image_afp_base64,
        'status_counts': status_counts,
        'status_amounts': status_amounts,
        'total_count': total_count,
        'grand_total_amount': f"{float(grand_total_amount):,.2f}",
    }

    template = get_template('pages/reports/tuition_summary_report.html')
    html = template.render(context)
    response = HttpResponse(content_type='application/pdf')

    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Tuition Summary Report As of ({formatted_start_date} - {formatted_end_date}).pdf"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"Tuition Summary Report As of ({formatted_start_date}).pdf"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"Tuition Summary Report As of ({formatted_end_date}).pdf"
    else:
        filename = "Tuition Summary Report.pdf"
        
    response['Content-Disposition'] = f'inline; filename="{filename}"'

    pisa_status = pisa.CreatePDF(BytesIO(html.encode("UTF-8")), dest=response)

    if pisa_status.err:
        return HttpResponse('We had some errors <pre>' + html + '</pre>')
    return response

#---------------------------------------------------------------EXPORT GRANTEES SUMMARY REPORT TO EXCEL-----------------------------------------------------#
def export_grantees_summary_report(request):
    # Get filter parameters (you can apply these filters later if needed)
    start_date_raw = request.GET.get('start_date')
    end_date_raw = request.GET.get('end_date')
    grantee_status = request.GET.get('grantee_status', None)
    sex = request.GET.get('sex', None)
    region = request.GET.get('region', None)
    province = request.GET.get('province', None)
    municipality = request.GET.get('municipality', None)
    mil_status = request.GET.get('mil_status', None)

    def format_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"

    formatted_start_date = format_date(start_date_raw)
    formatted_end_date = format_date(end_date_raw)

    # Create workbook
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Grantees Summary Report"
    worksheet.freeze_panes = "A2"

    headers = [
        "NR", "FULLNAME", "EMAIL ADDRESS", "CELLPHONE NUMBER", "PHONE NUMBER", "DATE OF BIRTH", "PLACE OF BIRTH",
        "RELIGION", "CIVIL STATUS", "SEX", "OFFICE",
        "ADDRESS", "AFPCAA", "MILITARY STATUS", "RELATIONSHIP", "GRANTEE STATUS"
    ]
    worksheet.append(headers)

    header_font = Font(bold=True, size=12)
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for cell in worksheet[1]:
        cell.font = header_font
        cell.alignment = header_alignment

    # Build queryset
    grantees = GranteeProfile.objects.select_related(
        'rank', 'bos', 'region', 'province', 'municipality', 'barangay', 'office',
        'grantee_afpcaa', 'grantee_status'
    ).prefetch_related('granteestatuslogs_set')

     # Subquery: Get latest status log date per grantee
    latest_log = GranteeStatusLogs.objects.filter(
        grantee=OuterRef('pk')
    ).order_by('-created_at')

    # Annotate grantee with latest log date
    grantees = grantees.annotate(
        latest_log_date=Subquery(latest_log.values('created_at')[:1])
    )

    # Filter only those whose latest log date is within the given range
    if start_date_raw:
        try:
            start_date = datetime.strptime(start_date_raw, "%Y-%m-%d").date()
            grantees = grantees.filter(latest_log_date__date__gte=start_date)
        except ValueError:
            pass

    if end_date_raw:
        try:
            end_date = datetime.strptime(end_date_raw, "%Y-%m-%d").date()
            grantees = grantees.filter(latest_log_date__date__lte=end_date)
        except ValueError:
            pass

    # Other filters
    if grantee_status:
        grantees = grantees.filter(grantee_status_id=grantee_status)

    if sex:
        grantees = grantees.filter(sex=sex)

    if region:
        grantees = grantees.filter(region_id=region)

    if province:
        grantees = grantees.filter(province_id=province)

    if municipality:
        grantees = grantees.filter(municipality_id=municipality)

    if mil_status:
        grantees = grantees.filter(grantee_afpcaa__afpcaa_mil_status_id=mil_status)

    for index, grantee in enumerate(grantees, start=1):
        # FULLNAME
        full_name = ""
        if grantee.rank: full_name += f"{grantee.rank.rank} "
        if grantee.firstname: full_name += f"{grantee.firstname} "
        if grantee.middle_name:
            initials = ''.join([n[0].upper() for n in grantee.middle_name.split()])
            full_name += f"{initials} "
        if grantee.lastname: full_name += f"{grantee.lastname} "
        if grantee.ext_name: full_name += f"{grantee.ext_name} "
        if grantee.bos: full_name += f"{grantee.bos.bos} "
        full_name = full_name.strip()

        # ADDRESS
        address_parts = [
            grantee.house_number,
            grantee.street,
            grantee.barangay.name if grantee.barangay else "",
            grantee.municipality.name if grantee.municipality else "",
            grantee.province.name if grantee.province else "",
            grantee.region.name if grantee.region else "",
        ]
        address = ", ".join(filter(None, address_parts))

        # AFPCAA name
        afpcaa_obj = grantee.afpcaa_set.first()
        afpcaa_name = str(afpcaa_obj) if afpcaa_obj else "N/A"
        afpcaa_mil_status = afpcaa_obj.afpcaa_mil_status.mil_status if afpcaa_obj and afpcaa_obj.afpcaa_mil_status else "N/A"

        row = [
            index,
            full_name,
            grantee.grantee_email or "",
            grantee.cp_number or "",
            grantee.phone_number or "",
            grantee.dob.strftime("%d-%b-%Y") if grantee.dob else "",
            grantee.pob or "",
            grantee.religion or "",
            grantee.civil_status or "",
            grantee.sex or "",
            str(grantee.office) if grantee.office else "",
            address,
            afpcaa_name,
            afpcaa_mil_status,
            grantee.afpcaa_relationship or "",
            str(grantee.grantee_status) if grantee.grantee_status else "",
        ]
        worksheet.append(row)

        for col_num, _ in enumerate(row, 1):
            cell = worksheet.cell(row=worksheet.max_row, column=col_num)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

    # Column widths (optional)
    col_widths = {
        1: 5, 
        2: 30, 
        3: 25, 
        4: 25, 
        5: 20, 
        6: 18, 
        7: 25,
        8: 20, 
        9: 15, 
        10: 10, 
        11: 18, 
        12: 45,
        13: 35, 
        14: 25, 
        15: 15, 
        16: 25
    }
    for col_num, width in col_widths.items():
        col_letter = worksheet.cell(row=1, column=col_num).column_letter
        worksheet.column_dimensions[col_letter].width = width

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Grantees Summary Report ({formatted_start_date} - {formatted_end_date}).xlsx"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"Grantees Summary Report ({formatted_start_date}).xlsx"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"Grantees Summary Report ({formatted_end_date}).xlsx"
    else:
        filename = "Grantees Summary Report.xlsx"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    workbook.save(response)
    return response
#--------------------------------------------------------------------END OF CODE---------------------------------------------------------------------#

#---------------------------------------------------------------EXPORT APPLICATION SUMMARY REPORT TO EXCEL-----------------------------------------------------#
def export_application_summary_report(request):
    # Get filter parameters (you can apply these filters later if needed)
    granteeId = request.GET.get('grantee', None)
    school = request.GET.get('school', None)
    program = request.GET.get('program', None)
    course = request.GET.get('course', None)
    educ_level = request.GET.get('educ_level', None)
    educyr_level = request.GET.get('educyr_level', None)
    app_status = request.GET.get('status', None)
    date_applied = request.GET.get('date_applied', None)
    date_approved = request.GET.get('date_approved', None)
    start_date_approved = request.GET.get('start_date_approved', None)
    end_date_approved = request.GET.get('end_date_approved', None)

    def format_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"

    formatted_start_date = format_date(start_date_approved)
    formatted_end_date = format_date(end_date_approved)

    # Create workbook
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Application Summary Report"
    worksheet.freeze_panes = "A2"

    headers = [
        "NR", "FULLNAME", "ADDRESS", "GRANTEE STATUS", "EDUCATIONAL LEVEL", "YEAR LEVEL",
        "SCHOOL", "PROGRAM", "APPLICATION STATUS", "DATE APPLIED", "DATE APPROVED",
        "SCHOOL YEAR APPLIED", "SCHOOL YEAR APPROVED", "COURSE", "GWA",
        "AFPCAA", "MILITARY STATUS", "RELATIONSHIP"
    ]
    worksheet.append(headers)

    header_font = Font(bold=True, size=12)
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for cell in worksheet[1]:
        cell.font = header_font
        cell.alignment = header_alignment

    # Get all applications with related grantees
    applications = Application.objects.select_related(
        'profile', 'educ_level', 'educyr_level', 'program', 'app_school', 'status'
    )

    # Apply filters to Application queryset
    if granteeId:
        applications = applications.filter(profile_id=granteeId)
    if school:
        applications = applications.filter(app_school_id=school)
    if program:
        applications = applications.filter(program_id=program)
    if course:
        applications = applications.filter(course__icontains=course)
    if educ_level:
        applications = applications.filter(educ_level_id=educ_level)
    if educyr_level:
        applications = applications.filter(educyr_level_id=educyr_level)
    if app_status:
        applications = applications.filter(status_id=app_status)
    if date_applied:
        try:
            applications = applications.filter(date_applied=datetime.strptime(date_applied, "%Y-%m-%d").date())
        except ValueError:
            pass
    if date_approved:
        try:
            applications = applications.filter(date_approved=datetime.strptime(date_approved, "%Y-%m-%d").date())
        except ValueError:
            pass
    if start_date_approved:
        try:
            start_date = datetime.strptime(start_date_approved, "%Y-%m-%d").date()
            applications = applications.filter(date_approved__gte=start_date)
        except ValueError:
            pass
    if end_date_approved:
        try:
            end_date = datetime.strptime(end_date_approved, "%Y-%m-%d").date()
            applications = applications.filter(date_approved__lte=end_date)
        except ValueError:
            pass

    applications = applications.order_by('profile__lastname', 'profile__firstname')

    for index, app in enumerate(applications, start=1):
        grantee = app.profile

        # Full name
        full_name = ""
        if grantee.rank: full_name += f"{grantee.rank.rank} "
        if grantee.firstname: full_name += f"{grantee.firstname} "
        if grantee.middle_name:
            initials = ''.join([n[0].upper() for n in grantee.middle_name.split()])
            full_name += f"{initials} "
        if grantee.lastname: full_name += f"{grantee.lastname} "
        if grantee.ext_name: full_name += f"{grantee.ext_name} "
        if grantee.bos: full_name += f"{grantee.bos.bos} "
        full_name = full_name.strip()

        # Address
        address_parts = [
            grantee.house_number,
            grantee.street,
            grantee.barangay.name if grantee.barangay else "",
            grantee.municipality.name if grantee.municipality else "",
            grantee.province.name if grantee.province else "",
            grantee.region.name if grantee.region else "",
        ]
        address = ", ".join(filter(None, address_parts))

        # AFPCAA
        afpcaa_obj = grantee.afpcaa_set.first()
        afpcaa_name = str(afpcaa_obj) if afpcaa_obj else "N/A"
        afpcaa_mil_status = afpcaa_obj.afpcaa_mil_status.mil_status if afpcaa_obj and afpcaa_obj.afpcaa_mil_status else "N/A"

        row = [
            index,
            full_name,
            address,
            str(grantee.grantee_status) if grantee.grantee_status else "",
            str(app.educ_level) if app.educ_level else "",
            str(app.educyr_level) if app.educyr_level else "",
            str(app.app_school) if app.app_school else "",
            str(app.program) if app.program else "",
            str(app.status) if app.status else "",
            app.date_applied.strftime('%d %B %Y') if app.date_applied else "",
            app.date_approved.strftime('%d %B %Y') if app.date_approved else "",
            app.schoolyr_applied or "",
            app.schoolyr_approved or "",
            app.course or "",
            float(app.gwa) if app.gwa is not None else "",
            afpcaa_name,
            afpcaa_mil_status,
            grantee.afpcaa_relationship or "",
        ]
        worksheet.append(row)

        for col_num, _ in enumerate(row, 1):
            cell = worksheet.cell(row=worksheet.max_row, column=col_num)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

    # Set column widths
    col_widths = {
        1: 5,
        2: 30,
        3: 40,
        4: 20,
        5: 20,
        6: 15,
        7: 25,
        8: 20,
        9: 20,
        10: 15,
        11: 15,
        12: 20,
        13: 20,
        14: 20,
        15: 10,
        16: 25,
        17: 20,
        18: 15
    }
    for col_num, width in col_widths.items():
        col_letter = worksheet.cell(row=1, column=col_num).column_letter
        worksheet.column_dimensions[col_letter].width = width

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Application Summary Report ({formatted_start_date} - {formatted_end_date}).xlsx"
    elif formatted_start_date != "N/A" and formatted_end_date == "N/A":
        filename = f"Application Summary Report ({formatted_start_date}).xlsx"
    elif formatted_start_date == "N/A" and formatted_end_date != "N/A":
        filename = f"Application Summary Report ({formatted_end_date}).xlsx"
    else:
        filename = "Application Summary Report.xlsx"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    workbook.save(response)
    return response
#--------------------------------------------------------------------END OF CODE---------------------------------------------------------------------#

#---------------------------------------------------------------EXPORT STIPEND SUMMARY REPORT TO EXCEL-----------------------------------------------------#
def export_stipend_summary_report(request):
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)
    stipend_status = request.GET.get('stipend_status', None)
    stipend_source = request.GET.get('stipend_source', None)
    granteeId = request.GET.get('grantee')
    program = request.GET.get('program')
    school = request.GET.get('school')
    educyr_level = request.GET.get('educyr_level')

    def format_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"

    formatted_start_date = format_date(start_date)
    formatted_end_date = format_date(end_date)

    # Create Excel workbook
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Stipend Summary Report"
    worksheet.freeze_panes = "A2"

    headers = [
        "NR", "FULLNAME", "ADDRESS", "GRANTEE STATUS", "EDUCATIONAL LEVEL", "YEAR LEVEL", "SCHOOL",
        "DATE PROCESSED", "PAYMENT NUMBER", "PERIOD COVERED", "AMOUNT", "AMOUNT IN WORDS", "ADDRESSEE", "POSITION",
        "DEMS NUMBER", "BANK NAME", "ACCOUNT NUMBER", "OR NUMBER", "OR DATE", "REMARKS", "DATE BOOKER", "PAYMENT ORDER",
        "DATE ACCOUNTANT", "DV NUMBER", "CHECK NUMBER", "OPERATIONS MANAGER", "ACCOUNTANT", "CHIEF", "BATCH FILE",
        "CREDIT CARD 1", "CREDIT CARD 2", "DEBIT CARD 1", "DEBIT CARD 2", "EBSO ACCOUNT", "MODE OF PAYMENT",
        "STIPEND SOURCE", "PAYMENT STATUS"
    ]
    worksheet.append(headers)

    header_font = Font(bold=True, size=12)
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for cell in worksheet[1]:
        cell.font = header_font
        cell.alignment = header_alignment

    # Get stipends and apply filters
    stipends = Stipend.objects.select_related(
        'application__profile', 'application__educ_level', 'application__educyr_level', 'application__app_school',
        'batch_file', 'mode_payment', 'payment_status', 'stipend_source',
        'debit1', 'debit2', 'credit1', 'credit2', 'ebso_acct'
    )

    if stipend_status:
        stipends = stipends.filter(payment_status_id=stipend_status)
    if stipend_source:
        stipends = stipends.filter(stipend_source_id=stipend_source)
    if start_date:
        try:
            stipends = stipends.filter(date_processed__gte=datetime.strptime(start_date, "%Y-%m-%d"))
        except ValueError:
            pass
    if end_date:
        try:
            stipends = stipends.filter(date_processed__lte=datetime.strptime(end_date, "%Y-%m-%d"))
        except ValueError:
            pass
    if granteeId:
        stipends = stipends.filter(application__profile_id=granteeId)
    if program:
        stipends = stipends.filter(application__program_id=program)
    if school:
        stipends = stipends.filter(application__app_school_id=school)
    if educyr_level:
        stipends = stipends.filter(application__educyr_level_id=educyr_level)

    stipends = stipends.order_by('application__profile__lastname')

    for idx, stipend in enumerate(stipends, 1):
        app = stipend.application
        profile = app.profile

        # Full name
        full_name = ""
        if profile.rank: full_name += f"{profile.rank.rank} "
        if profile.firstname: full_name += f"{profile.firstname} "
        if profile.middle_name:
            initials = ''.join([n[0].upper() for n in profile.middle_name.split()])
            full_name += f"{initials} "
        if profile.lastname: full_name += f"{profile.lastname} "
        if profile.ext_name: full_name += f"{profile.ext_name} "
        if profile.bos: full_name += f"{profile.bos.bos}"
        full_name = full_name.strip()

        address_parts = [
            profile.house_number,
            profile.street,
            profile.barangay.name if profile.barangay else "",
            profile.municipality.name if profile.municipality else "",
            profile.province.name if profile.province else "",
            profile.region.name if profile.region else "",
        ]
        address = ", ".join(filter(None, address_parts))

        row = [
            idx,
            full_name,
            address,
            str(profile.grantee_status) if profile.grantee_status else "",
            str(app.educ_level) if app.educ_level else "",
            str(app.educyr_level) if app.educyr_level else "",
            str(app.app_school) if app.app_school else "",
            stipend.date_processed.strftime('%d %B %Y') if stipend.date_processed else "",
            stipend.payment_number or "",
            stipend.period_covered or "",
            float(stipend.amount),
            stipend.amount_words or "",
            stipend.addressee or "",
            stipend.position or "",
            stipend.dems_number or "",
            stipend.bank_name or "",
            stipend.acct_number or "",
            stipend.or_number or "",
            stipend.or_date.strftime('%d %B %Y') if stipend.or_date else "",
            stipend.remarks or "",
            stipend.date_booker.strftime('%d %B %Y') if stipend.date_booker else "",
            stipend.payment_order or "",
            stipend.date_accountant.strftime('%d %B %Y') if stipend.date_accountant else "",
            stipend.dv_number or "",
            stipend.check_number or "",
            stipend.opns_manager or "",
            stipend.accountant or "",
            stipend.chief or "",
            str(stipend.batch_file) if stipend.batch_file else "",
            str(stipend.credit1) if stipend.credit1 else "",
            str(stipend.credit2) if stipend.credit2 else "",
            str(stipend.debit1) if stipend.debit1 else "",
            str(stipend.debit2) if stipend.debit2 else "",
            str(stipend.ebso_acct) if stipend.ebso_acct else "",
            str(stipend.mode_payment) if stipend.mode_payment else "",
            str(stipend.stipend_source) if stipend.stipend_source else "",
            str(stipend.payment_status) if stipend.payment_status else "",
        ]
        worksheet.append(row)

        for col_num, value in enumerate(row, 1):
            cell = worksheet.cell(row=worksheet.max_row, column=col_num)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

            # Format AMOUNT column (Column 11) with commas and 2 decimal places
            if col_num == 11 and isinstance(value, (int, float)):
                cell.number_format = '#,##0.00'

    # Set specific column widths for better readability
    col_widths = {
        1: 5,     # NR
        2: 30,    # FULLNAME
        3: 40,    # ADDRESS
        4: 20,    # GRANTEE STATUS
        5: 20,    # EDUCATIONAL LEVEL
        6: 15,    # YEAR LEVEL
        7: 25,    # SCHOOL
        8: 18,    # DATE PROCESSED
        9: 20,    # PAYMENT NUMBER
        10: 20,   # PERIOD COVERED
        11: 15,   # AMOUNT
        12: 30,   # AMOUNT IN WORDS
        13: 25,   # ADDRESSEE
        14: 20,   # POSITION
        15: 20,   # DEMS NUMBER
        16: 25,   # BANK NAME
        17: 20,   # ACCOUNT NUMBER
        18: 20,   # OR NUMBER
        19: 18,   # OR DATE
        20: 30,   # REMARKS
        21: 18,   # DATE BOOKER
        22: 20,   # PAYMENT ORDER
        23: 20,   # DATE ACCOUNTANT
        24: 20,   # DV NUMBER
        25: 20,   # CHECK NUMBER
        26: 25,   # OPERATIONS MANAGER
        27: 25,   # ACCOUNTANT
        28: 25,   # CHIEF
        29: 25,   # BATCH FILE
        30: 20,   # CREDIT CARD 1
        31: 20,   # CREDIT CARD 2
        32: 20,   # DEBIT CARD 1
        33: 20,   # DEBIT CARD 2
        34: 20,   # EBSO ACCOUNT
        35: 20,   # MODE OF PAYMENT
        36: 20,   # STIPEND SOURCE
        37: 20,   # PAYMENT STATUS
    }

    for col_num, width in col_widths.items():
        col_letter = worksheet.cell(row=1, column=col_num).column_letter
        worksheet.column_dimensions[col_letter].width = width

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Stipend Summary Report ({formatted_start_date} - {formatted_end_date}).xlsx"
    elif formatted_start_date != "N/A":
        filename = f"Stipend Summary Report ({formatted_start_date}).xlsx"
    elif formatted_end_date != "N/A":
        filename = f"Stipend Summary Report ({formatted_end_date}).xlsx"
    else:
        filename = "Stipend Summary Report.xlsx"

    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response
#--------------------------------------------------------------------END OF CODE---------------------------------------------------------------------#
#---------------------------------------------------------------EXPORT STIPEND SUMMARY REPORT TO EXCEL-----------------------------------------------------#
def export_tuition_summary_report(request):
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)
    tuition_status = request.GET.get('tuition_status', None)
    tuition_source = request.GET.get('tuition_source', None)
    granteeId = request.GET.get('grantee')
    program = request.GET.get('program')
    school = request.GET.get('school')
    educyr_level = request.GET.get('educyr_level')

    def format_date(date_str):
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").strftime("%d %B %Y")
        except (ValueError, TypeError):
            return "N/A"

    formatted_start_date = format_date(start_date)
    formatted_end_date = format_date(end_date)

    # Create Excel workbook
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Tuition Summary Report"
    worksheet.freeze_panes = "A2"

    headers = [
        "NR", "FULLNAME", "ADDRESS", "GRANTEE STATUS", "EDUCATIONAL LEVEL", "YEAR LEVEL", "SCHOOL",
        "DATE PROCESSED", "PAYMENT NUMBER", "PERIOD COVERED", "AMOUNT", "AMOUNT IN WORDS", "ADDRESSEE", "POSITION",
        "DEMS NUMBER", "BANK NAME", "ACCOUNT NUMBER", "OR NUMBER", "OR DATE", "REMARKS", "DATE BOOKER", "PAYMENT ORDER",
        "DATE ACCOUNTANT", "DV NUMBER", "CHECK NUMBER", "OPERATIONS MANAGER", "ACCOUNTANT", "CHIEF", "BATCH FILE",
        "CREDIT CARD 1", "CREDIT CARD 2", "DEBIT CARD 1", "DEBIT CARD 2", "EBSO ACCOUNT", "MODE OF PAYMENT",
        "TUITION SOURCE", "PAYMENT STATUS"
    ]
    worksheet.append(headers)

    header_font = Font(bold=True, size=12)
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for cell in worksheet[1]:
        cell.font = header_font
        cell.alignment = header_alignment

    # Get tuition and apply filters
    tuition = TuitionFee.objects.select_related(
        'application__profile', 'application__educ_level', 'application__educyr_level', 'application__app_school',
        'batch_file', 'mode_payment', 'payment_status', 'tuition_source',
        'debit1', 'debit2', 'credit1', 'credit2', 'ebso_acct'
    )

    if tuition_status:
        tuition = tuition.filter(payment_status_id=tuition_status)
    if tuition_source:
        tuition = tuition.filter(tuition_source_id=tuition_source)
    if start_date:
        try:
            tuition = tuition.filter(date_processed__gte=datetime.strptime(start_date, "%Y-%m-%d"))
        except ValueError:
            pass
    if end_date:
        try:
            tuition = tuition.filter(date_processed__lte=datetime.strptime(end_date, "%Y-%m-%d"))
        except ValueError:
            pass
    if granteeId:
        tuition = tuition.filter(application__profile_id=granteeId)
    if program:
        tuition = tuition.filter(application__program_id=program)
    if school:
        tuition = tuition.filter(application__app_school_id=school)
    if educyr_level:
        tuition = tuition.filter(application__educyr_level_id=educyr_level)

    tuition = tuition.order_by('application__profile__lastname')

    for idx, tuition in enumerate(tuition, 1):
        app = tuition.application
        profile = app.profile

        # Full name
        full_name = ""
        if profile.rank: full_name += f"{profile.rank.rank} "
        if profile.firstname: full_name += f"{profile.firstname} "
        if profile.middle_name:
            initials = ''.join([n[0].upper() for n in profile.middle_name.split()])
            full_name += f"{initials} "
        if profile.lastname: full_name += f"{profile.lastname} "
        if profile.ext_name: full_name += f"{profile.ext_name} "
        if profile.bos: full_name += f"{profile.bos.bos}"
        full_name = full_name.strip()

        address_parts = [
            profile.house_number,
            profile.street,
            profile.barangay.name if profile.barangay else "",
            profile.municipality.name if profile.municipality else "",
            profile.province.name if profile.province else "",
            profile.region.name if profile.region else "",
        ]
        address = ", ".join(filter(None, address_parts))

        row = [
            idx,
            full_name,
            address,
            str(profile.grantee_status) if profile.grantee_status else "",
            str(app.educ_level) if app.educ_level else "",
            str(app.educyr_level) if app.educyr_level else "",
            str(app.app_school) if app.app_school else "",
            tuition.date_processed.strftime('%d %B %Y') if tuition.date_processed else "",
            tuition.payment_number or "",
            tuition.period_covered or "",
            float(tuition.amount),
            tuition.amount_words or "",
            tuition.addressee or "",
            tuition.position or "",
            tuition.dems_number or "",
            tuition.bank_name or "",
            tuition.acct_number or "",
            tuition.or_number or "",
            tuition.or_date.strftime('%d %B %Y') if tuition.or_date else "",
            tuition.remarks or "",
            tuition.date_booker.strftime('%d %B %Y') if tuition.date_booker else "",
            tuition.payment_order or "",
            tuition.date_accountant.strftime('%d %B %Y') if tuition.date_accountant else "",
            tuition.dv_number or "",
            tuition.check_number or "",
            tuition.opns_manager or "",
            tuition.accountant or "",
            tuition.chief or "",
            str(tuition.batch_file) if tuition.batch_file else "",
            str(tuition.credit1) if tuition.credit1 else "",
            str(tuition.credit2) if tuition.credit2 else "",
            str(tuition.debit1) if tuition.debit1 else "",
            str(tuition.debit2) if tuition.debit2 else "",
            str(tuition.ebso_acct) if tuition.ebso_acct else "",
            str(tuition.mode_payment) if tuition.mode_payment else "",
            str(tuition.tuition_source) if tuition.tuition_source else "",
            str(tuition.payment_status) if tuition.payment_status else "",
        ]
        worksheet.append(row)

        for col_num, value in enumerate(row, 1):
            cell = worksheet.cell(row=worksheet.max_row, column=col_num)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal='left')

            # Format AMOUNT column (Column 11) with commas and 2 decimal places
            if col_num == 11 and isinstance(value, (int, float)):
                cell.number_format = '#,##0.00'

    # Set specific column widths for better readability
    col_widths = {
        1: 5,     # NR
        2: 30,    # FULLNAME
        3: 40,    # ADDRESS
        4: 20,    # GRANTEE STATUS
        5: 20,    # EDUCATIONAL LEVEL
        6: 15,    # YEAR LEVEL
        7: 25,    # SCHOOL
        8: 18,    # DATE PROCESSED
        9: 20,    # PAYMENT NUMBER
        10: 20,   # PERIOD COVERED
        11: 15,   # AMOUNT
        12: 30,   # AMOUNT IN WORDS
        13: 25,   # ADDRESSEE
        14: 20,   # POSITION
        15: 20,   # DEMS NUMBER
        16: 25,   # BANK NAME
        17: 20,   # ACCOUNT NUMBER
        18: 20,   # OR NUMBER
        19: 18,   # OR DATE
        20: 30,   # REMARKS
        21: 18,   # DATE BOOKER
        22: 20,   # PAYMENT ORDER
        23: 20,   # DATE ACCOUNTANT
        24: 20,   # DV NUMBER
        25: 20,   # CHECK NUMBER
        26: 25,   # OPERATIONS MANAGER
        27: 25,   # ACCOUNTANT
        28: 25,   # CHIEF
        29: 25,   # BATCH FILE
        30: 20,   # CREDIT CARD 1
        31: 20,   # CREDIT CARD 2
        32: 20,   # DEBIT CARD 1
        33: 20,   # DEBIT CARD 2
        34: 20,   # EBSO ACCOUNT
        35: 20,   # MODE OF PAYMENT
        36: 20,   # TUITION SOURCE
        37: 20,   # PAYMENT STATUS
    }

    for col_num, width in col_widths.items():
        col_letter = worksheet.cell(row=1, column=col_num).column_letter
        worksheet.column_dimensions[col_letter].width = width

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if formatted_start_date != "N/A" and formatted_end_date != "N/A":
        filename = f"Tuition Summary Report ({formatted_start_date} - {formatted_end_date}).xlsx"
    elif formatted_start_date != "N/A":
        filename = f"Tuition Summary Report ({formatted_start_date}).xlsx"
    elif formatted_end_date != "N/A":
        filename = f"Tuition Summary Report ({formatted_end_date}).xlsx"
    else:
        filename = "Tuition Summary Report.xlsx"

    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response