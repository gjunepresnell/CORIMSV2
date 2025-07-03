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
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            queryset = queryset.filter(latest_status_created_at__date__gte=start)
        except ValueError:
            pass

    end_date = self.request.GET.get('end_date')
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            queryset = queryset.filter(latest_status_created_at__date__lte=end)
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
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            queryset = queryset.filter(latest_status_created_at__date__gte=start)
        except ValueError:
            pass

    end_date = self.request.GET.get('end_date')
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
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

    educ_level = self.request.GET.get('educ_level', None)
    if educ_level:
        queryset = queryset.filter(educ_level_id=educ_level)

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

    if start_date_raw and end_date_raw:
        try:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            end = datetime.strptime(end_date_raw, "%Y-%m-%d")
            # Optional: include the whole end day if datetime has time component
            end = end.replace(hour=23, minute=59, second=59)
            queryset = queryset.filter(date_approved__range=(start, end))
        except ValueError:
            pass
    elif start_date_raw:
        try:
            start = datetime.strptime(start_date_raw, "%Y-%m-%d")
            queryset = queryset.filter(date_approved__gte=start)
        except ValueError:
            pass
    elif end_date_raw:
        try:
            end = datetime.strptime(end_date_raw, "%Y-%m-%d")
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
            if start_date_approved:
                start = datetime.strptime(start_date_approved, "%Y-%m-%d")
            else:
                start = datetime.min
            if end_date_approved:
                end = datetime.strptime(end_date_approved, "%Y-%m-%d")
            else:
                end = datetime.max
            application = application.filter(date_approved__range=(start, end))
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
        profile__grantee_status__grantee_status='Disconnected/Terminated'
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
            'bg_color': '#ff0000',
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
    if formatted_start_date != "N/A":
        filename = f"Application Summary Report As of ({formatted_start_date} - {today}).pdf"
    else:
        filename = f"Application Summary Report.pdf"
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
