from django.core.management.base import BaseCommand
from home.models import *
from finance.models import *
class Command(BaseCommand):
    help = 'Seed the database with dummy data'

    def handle(self, *args, **kwargs):

        # Office Categories
        categories = ['Command', 'Personal Staff', 'Special Staff', 'Coordinating Staff', 'AFPWSSUs', 'UCs', 'MS','Corps']
        category_instances = {}
        for category in categories:
            category_instances[category], _ = OfficeCategory.objects.get_or_create(category=category)

        # Offices
        offices_data = [
            {'office': 'PA', 'office_name': None, 'office_category': 'MS', 'program': '1'},
            {'office': 'PAF', 'office_name': None, 'office_category': 'MS', 'program': '2'},
            {'office': 'PN', 'office_name': None, 'office_category': 'MS', 'program': '3'},
            {'office': 'OCSAFP', 'office_name': None, 'office_category': 'Command', 'program': '4'},
            {'office': 'OVCSAFP', 'office_name': None, 'office_category': 'Command', 'program': '4'},
            {'office': 'OTDCSAFP', 'office_name': None, 'office_category': 'Command', 'program': '4'},
            {'office': 'OJ1', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ2', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ3', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ4', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ5', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ6', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ7', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ8', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ9', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'OJ10', 'office_name': None, 'office_category': 'Coordinating Staff', 'program': '4'},
            {'office': 'AFPSM', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OESPA', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OLA', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OSJS', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OSSSM', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OTIA', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'OTIG', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'PAO, AFP', 'office_name': None, 'office_category': 'Personal Staff', 'program': '4'},
            {'office': 'AFPCC', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPCLOAC', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPEBSO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPIMAC', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPPDO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPREO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPSEMO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'AFPSJPSCC', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'GHQPFO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'GHQSAO', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'ODPROF', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OSPS', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTAG', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTCCHS', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTCDS', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTCE', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTCN', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTJAG', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTPMG', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTQMG', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'OTSG', 'office_name': None, 'office_category': 'Special Staff', 'program': '4'},
            {'office': 'NOLCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'SOLCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'WESCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'VISCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'EASTMINCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'WESMINCOM', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'JTF-NCR', 'office_name': None, 'office_category': 'UCs', 'program': '4'},
            {'office': 'AFPAC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPCES', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPCyG', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPETDC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPFC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPHSC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPLSC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPPGMC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPPKOC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPPS', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'AFPRESCOM', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'CEISSAFP', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'CRSAFP', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'GHQ & HSC', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'ISAFP', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
            {'office': 'PMA', 'office_name': None, 'office_category': 'AFPWSSUs', 'program': '4'},
        ]
        for office_data in offices_data:
            office_category_instance = category_instances[office_data['office_category']]
            Office.objects.update_or_create(
                office=office_data['office'],
                defaults={
                    'office_name': office_data['office_name'],
                    'office_category': category_instances[office_data['office_category']],
                    'program': office_data['program']
                }
            )

        # Ranks
        rows = [
            {'rank':'GEN', 'rank_full':'General', 'grade':'10', 'type':'Officer'},
            {'rank':'ADM', 'rank_full':'Admiral', 'grade':'10', 'type':'Officer'},
            {'rank':'LTGEN', 'rank_full':'Lieutenant General', 'grade':'9', 'type':'Officer'},
            {'rank':'VADM', 'rank_full':'Vice Admiral', 'grade':'9', 'type':'Officer'},
            {'rank':'MGEN', 'rank_full':'Major General', 'grade':'8', 'type':'Officer'},
            {'rank':'RADM', 'rank_full':'Rear Admiral', 'grade':'8', 'type':'Officer'},
            {'rank':'BGEN', 'rank_full':'Brigadier General', 'grade':'7', 'type':'Officer'},
            {'rank':'COMMO', 'rank_full':'Commodore', 'grade':'7', 'type':'Officer'},
            {'rank':'COL', 'rank_full':'Colonel', 'grade':'6', 'type':'Officer'},
            {'rank':'CAPT', 'rank_full':'Captain', 'grade':'6', 'type':'Officer'},
            {'rank':'LTC', 'rank_full':'Lieutenant Colonel', 'grade':'5', 'type':'Officer'},
            {'rank':'CDR', 'rank_full':'Commander', 'grade':'5', 'type':'Officer'},
            {'rank':'MAJ', 'rank_full':'Major', 'grade':'4', 'type':'Officer'},
            {'rank':'LCDR', 'rank_full':'Lieutenant Commander', 'grade':'4', 'type':'Officer'},
            {'rank':'CPT', 'rank_full':'Captain', 'grade':'3', 'type':'Officer'},
            {'rank':'LT', 'rank_full':'Lieutenant', 'grade':'3', 'type':'Officer'},
            {'rank':'1LT', 'rank_full':'First Lieutenant', 'grade':'2', 'type':'Officer'},
            {'rank':'LTJG', 'rank_full':'Lieutenant Junior Grade', 'grade':'2', 'type':'Officer'},
            {'rank':'2LT', 'rank_full':'Second Lieutenant', 'grade':'1', 'type':'Officer'},
            {'rank':'ENS', 'rank_full':'Ensign', 'grade':'1', 'type':'Officer'},
            {'rank':'FCMS', 'rank_full':'First Chief Master Sergeant', 'grade':'10', 'type':'EP'},
            {'rank':'CMSg', 'rank_full':'Chief Master Sergeant', 'grade':'9', 'type':'EP'},
            {'rank':'MCPO', 'rank_full':'Master Chief Petty Officer', 'grade':'9', 'type':'EP'},
            {'rank':'SMSg', 'rank_full':'Senior Master Sergeant', 'grade':'8', 'type':'EP'},
            {'rank':'SCPO', 'rank_full':'Senior Chief Petty Officer', 'grade':'8', 'type':'EP'},
            {'rank':'CPO', 'rank_full':'Chief Petty Officer', 'grade':'7', 'type':'EP'},
            {'rank':'MSg', 'rank_full':'Master Sergeant', 'grade':'7', 'type':'EP'},
            {'rank':'TSg', 'rank_full':'Technical Sergeant', 'grade':'6', 'type':'EP'},
            {'rank':'PO1', 'rank_full':'Petty officer, first class', 'grade':'6', 'type':'EP'},
            {'rank':'SSg', 'rank_full':'Staff Sergeant', 'grade':'5', 'type':'EP'},
            {'rank':'PO2', 'rank_full':'Petty officer, second class', 'grade':'5', 'type':'EP'},
            {'rank':'Sgt', 'rank_full':'Sergeant', 'grade':'4', 'type':'EP'},
            {'rank':'PO3', 'rank_full':'Petty officer, third class', 'grade':'4', 'type':'EP'},
            {'rank':'Cpl', 'rank_full':'Corporal', 'grade':'3', 'type':'EP'},
            {'rank':'A1C', 'rank_full':'Airman First Class', 'grade':'3', 'type':'EP'},
            {'rank':'SN1', 'rank_full':'Seaman First Class', 'grade':'3', 'type':'EP'},
            {'rank':'AW1C', 'rank_full':'Airwoman First Class', 'grade':'3', 'type':'EP'},
            {'rank':'FN1', 'rank_full':'Fireman First Class', 'grade':'3', 'type':'EP'},
            {'rank':'Pfc', 'rank_full':'Private First Class', 'grade':'2', 'type':'EP'},
            {'rank':'A2C', 'rank_full':'Airman Second Class', 'grade':'2', 'type':'EP'},
            {'rank':'SN2', 'rank_full':'Seaman Second Class', 'grade':'2', 'type':'EP'},
            {'rank':'AW2C', 'rank_full':'Airwoman Second Class', 'grade':'2', 'type':'EP'},
            {'rank':'FN2', 'rank_full':'Fireman Second Class', 'grade':'2', 'type':'EP'},
            {'rank':'Pvt', 'rank_full':'Private', 'grade':'1', 'type':'EP'},
            {'rank':'AM', 'rank_full':'Airman', 'grade':'1', 'type':'EP'},
            {'rank':'ASN', 'rank_full':'Apprentice Seaman', 'grade':'1', 'type':'EP'},
            {'rank':'AW', 'rank_full':'Airwoman', 'grade':'1', 'type':'EP'},
            {'rank':'AF', 'rank_full':'Apprentice Fireman', 'grade':'1', 'type':'EP'},
            {'rank':'Mr', 'rank_full':'Mister', 'grade':'1', 'type':'CHR'},
            {'rank':'Ms', 'rank_full':'Miss', 'grade':'1', 'type':'CHR'},
        ]        
        for row in rows:
            obj, created = Rank.objects.update_or_create(
                rank=row['rank'], defaults=row
            )
            
        # BOS
        rows = [
            {'bos':'PA', 'ms':'PA'},
            {'bos':'PN', 'ms':'PN'},
            {'bos':'PN(M)', 'ms':'PN'},
            {'bos':'PAF', 'ms':'PAF'},
            {'bos':'JAGS', 'ms':'TAS'},
            {'bos':'MC', 'ms':'TAS'},
            {'bos':'NC', 'ms':'TAS'},
            {'bos':'MAC', 'ms':'TAS'},
            {'bos':'DS', 'ms':'TAS'},
            {'bos':'VC', 'ms':'TAS'},
            {'bos':'CHS', 'ms':'TAS'},
            {'bos':'PROF', 'ms':'TAS'},
            {'bos':'CHR', 'ms':'CHR'},
        ]
        for row in rows:
            obj, created = BOS.objects.update_or_create(
                bos=row['bos'], defaults=row
            )
            
        # Roles
        rows = [
                {'role': 'Applicant'},
                {'role': 'Grantee'},
                {'role': 'Admin'},
                {'role': 'EBSO'},
                {'role': 'CSS'},
                {'role': 'EPA'},
                {'role': 'Finance'},
                {'role': 'Super Administrator'},
        ]
        for row in rows:
            obj, created = Role.objects.update_or_create(
                role=row['role'], defaults=row
            )

        # Options
        rows = [
            {'app_name':'AFPEBSO Grantee Information Management System', 'app_brand':'AFPEBSO GIMS', 'app_description':'', 'app_logo':'logo/default-logo.png', 'theme':'dark', 'theme_color':'navy', 'upload_max_size':'5120'},
        ]
        for row in rows:
            obj, created = Option.objects.update_or_create(
                app_brand=row['app_brand'], defaults=row
            )

        # Programs
        rows = [
            {"program_name": "PD 577", "program_description": "Presidential Decree 577 Program"},
            {"program_name": "RA 6963", "program_description": "Republic Act 6963 Program"},
            {"program_name": "RA 9049 (MOV)", "program_description": "Republic Act 9049 - Medal of Valor"},
            {"program_name": "RA 9049 (RETIRED)", "program_description": "Republic Act 9049 - Retired Personnel"},
            {"program_name": "RA 9049 (ACTIVE)", "program_description": "Republic Act 9049 - Active Personnel"},
            {"program_name": "CAFGUAA", "program_description": "Citizen Armed Force Geographical Unit Active Auxiliary"},
            {"program_name": "DCP", "program_description": "Direct Commission Program"},
            {"program_name": "MOA", "program_description": "Memorandum of Agreement Program"},
            {"program_name": "AFPMBAI-GRADE", "program_description": "AFP MBAI Grade Level Program"},
            {"program_name": "SMSFI", "program_description": "Social Medical Support Fund Initiative"},
            {"program_name": "SMC", "program_description": "San Miguel Corporation Partnership"},
            {"program_name": "PVAO", "program_description": "Philippine Veterans Affairs Office Program"},
            {"program_name": "LBFI", "program_description": "LBFI Scholarship Program"},
            {"program_name": "SGTI", "program_description": "SGTI Support Initiative"},
            {"program_name": "DFC", "program_description": "Defense Finance Corporation"},
            {"program_name": "REACH", "program_description": "Reach Out Program"},
            {"program_name": "TLDC", "program_description": "Technical Learning and Development Center"},
            {"program_name": "MDFI", "program_description": "Military Development and Financial Initiative"},
            {"program_name": "DIMALUPIG", "program_description": "Dimalupig Program Initiative"},
            {"program_name": "DES", "program_description": "Defense Education Scholarship"},
            {"program_name": "MBAI SGTI (REG)", "program_description": "MBAI Regular SGTI Program"},
            {"program_name": "UNTV", "program_description": "UNTV Public Service Program"},
            {"program_name": "HERO", "program_description": "Hero Assistance Program"},
            {"program_name": "MBAI (MOA)", "program_description": "MBAI Program under Memorandum of Agreement"},
        ]
        for row in rows:
            obj, created = Program.objects.update_or_create(
                program_name=row['program_name'], defaults=row
            )

        # Mil Status
        rows = [
                {'mil_status': 'Kia/CDD-B'},
                {'mil_status': 'LOD'},
                {'mil_status': 'CDD-NB'},
                {'mil_status': 'Active Dependent'},
                {'mil_status': 'Military Personnel'},
                {'mil_status': 'Medal of Valor'},
                {'mil_status': 'AFP Civilian HR'},
                {'mil_status': 'AFP Retired'},
        ]
        for row in rows:
            obj, created = MilStatus.objects.update_or_create(
                mil_status=row['mil_status'], defaults=row
            )

        # AFPCAA Classification
        rows = [
                {'afpcaa_classification': 'Officer'},
                {'afpcaa_classification': 'Enlisted Personnel'},
                {'afpcaa_classification': 'CAFGUAA'},
        ]
        for row in rows:
            obj, created = AFPCAAClassification.objects.update_or_create(
                afpcaa_classification=row['afpcaa_classification'], defaults=row
            )
        

        # Educ Level
        rows = [
                {'educ_level': 'Elementary'},
                {'educ_level': 'High School'},
                {'educ_level': 'College'},
                {'educ_level': 'Graduate School'},
                {'educ_level': 'Tech-Voc'},
        ]
        for row in rows:
            obj, created = EducLevel.objects.update_or_create(
                educ_level=row['educ_level'], defaults=row
            )

        # Educ Grade Level
        grade_levels = [
            {'educ_level': 'Elementary', 'grades': ['Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5', 'Grade 6']},
            {'educ_level': 'High School', 'grades': ['Grade 7', 'Grade 8', 'Grade 9', 'Grade 10']},
            {'educ_level': 'Senior High School', 'grades': ['Grade 11', 'Grade 12']},
            {'educ_level': 'College', 'grades': ['1st Year - 1st Sem','1st Year - 2nd Sem', '1st Year - 3rd Sem', '2nd Year - 1st Sem', '2nd Year - 2nd Sem', '2nd Year - 3rd Sem', '3rd Year - 1st Sem', '3rd Year - 2nd Sem', '3rd Year - 3rd Sem', '4th Year - 1st Sem', '4th Year - 2nd Sem', '4th Year - 3rd Sem', '5th Year - 1st Sem', '5th Year - 2nd Sem', '5th Year - 3rd Sem']},
            {'educ_level': 'Graduate School', 'grades': ['Masteral', 'Doctorate']},
            {'educ_level': 'Tech-Voc', 'grades': ['NC I', 'NC II', 'NC III', 'NC IV']},
        ]
        for level in grade_levels:
            try:
             educ_level_obj = EducLevel.objects.get(educ_level=level['educ_level'])
            except EducLevel.DoesNotExist:
             continue
            for grade in level['grades']:
             EducGradeLevel.objects.update_or_create(
                educ_level=educ_level_obj,
                educ_grade_level=grade,
                defaults={'educ_level': educ_level_obj, 'educ_grade_level': grade}
            )
        
        # Application Status
        rows = [
                {'app_status': 'Pending'},
                {'app_status': 'Complete Requirements'},
                {'app_status': 'Incomplete Requirements'},
                {'app_status': 'Cancelled'},
                {'app_status': 'Disqualified'},
        ]
        for row in rows:
            obj, created = AppStatus.objects.update_or_create(
                app_status=row['app_status'], defaults=row
            )

        # Grantee Status
        rows = [
                {'grantee_status': 'New Grantee'},
                {'grantee_status': 'Continuing Grantee'},
                {'grantee_status': 'Inactive'},
                {'grantee_status': 'Graduated'},
                {'grantee_status': 'Disconnected/ Terminated'},
        ]
        for row in rows:
            obj, created = GranteeStatus.objects.update_or_create(
                grantee_status=row['grantee_status'], defaults=row
            )

        # Tuition/Stipend Status
        rows = [
                {'ts_status': 'Pending'},
                {'ts_status': 'On Process'},
                {'ts_status': 'Paid'},
                {'ts_status': 'Approved'},

        ]
        for row in rows:
            obj, created = TSStatus.objects.update_or_create(
                ts_status=row['ts_status'], defaults=row
            )

        # School List
        rows = [
            {'school_list': 'Asia Pacific College', 'school_address': '3 Humabon Palace, Magallanes, Makati City ', 'school_category': 'Private'},
            {'school_list': 'Assumption College', 'school_address': 'San Lorenzo Drive, San Lorenzo Village, Makati City', 'school_category': 'Private'},
            {'school_list': 'De la Salle-College of Saint Benilde', 'school_address': 'Taft Avenue, Manila', 'school_category': 'Private'},
            {'school_list': 'Don Bosco Technical College', 'school_address': '736 Gen. Kalentong St., Mandaluyong City', 'school_category': 'Private'},
            {'school_list': 'FEU Institute of Technology', 'school_address': 'P. Paredes St., Sampaloc Manila', 'school_category': 'Private'},
            {'school_list': 'Gateways Institute of Science and Technology', 'school_address': 'Address', 'school_category': 'Private'},
            {'school_list': 'La Salle Green Hills', 'school_address': '343 Ortigas Avenue, Mandaluyong City', 'school_category': 'Private'},
            {'school_list': 'Learn and Explore Montessori School', 'school_address': '#5 Gen. Espino St. Zone 6 Brgy. South Signal Village, Taguig', 'school_category': 'Private'},
            {'school_list': 'Manila Business College', 'school_address': '1671-1689 Alvarez St. cor. M. Hizon St., Sta. Cruz, Manila', 'school_category': 'Private'},
            {'school_list': 'National University', 'school_address': '551 M.F. Jhocson St, Sampaloc, Manila, 1008 Metro Manila', 'school_category': 'Private'},
            {'school_list': 'Philippine College of Criminology', 'school_address': '641 Sales St, Quiapo, Manila', 'school_category': 'Private'},
            {'school_list': 'Philippine Womens University', 'school_address': '1743 Taft Avenue. Malate, Manila', 'school_category': 'Private'},
            {'school_list': 'Roosevelt College', 'school_address': 'Sumulong Highway, Cainta, Rizal', 'school_category': 'Private'},
            {'school_list': 'St. Dominic Savio College', 'school_address': 'MT View Homes Pangarap, Blk 1 Lot 6 Quirino Highway, 186 Tala, Caloocan, 1400 Metro Manila', 'school_category': 'Private'},
            {'school_list': 'St. Jude College', 'school_address': 'Dimansalang corner Don Quijote Streets, Sampaloc, City of Manila', 'school_category': 'Private'},
            {'school_list': 'Trinity University of Asia', 'school_address': 'Cathedral heights, 275 E. Rodriguez Sr. Ave., QC', 'school_category': 'Private'},
            {'school_list': 'University of Makati', 'school_address': 'J.P. Rizal Ext., West Rembo, Makati City', 'school_category': 'Public'},
            {'school_list': 'World Citi Colleges', 'school_address': '960 Aurora Blvd., Quezon City', 'school_category': 'Private'},
            {'school_list': 'Xavier School Educational and Trust Fund Inc.', 'school_address': 'Unit 7A, The Valero Tower, 122 Valero Street, Salcedo Village, Makati City', 'school_category': 'Private'},
            {'school_list': 'Ago Medical and Educational Center', 'school_address': 'Rizal Street, Legazpi City, Albay 4500', 'school_category': 'Private'},
            {'school_list': 'Bicol Christian College of Medicine (BCCM)', 'school_address': 'Rizal Street, Legazpi City, Albay 4500', 'school_category': 'Private'},
            {'school_list': 'Bicol College', 'school_address': 'Cor. J.P. Rizal & R.F. Tabuena Sts. Daraga, Albay', 'school_category': 'Private'},
            {'school_list': 'Computer Arts and Technological College', 'school_address': 'Balintawak St., Legazpi City, Albay', 'school_category': 'Private'},
            {'school_list': 'Divine Word College of Legazpi', 'school_address': 'Rizal Street, Legazpi City, Albay', 'school_category': 'Private'},
            {'school_list': 'Our Lady of Salvation College', 'school_address': 'San Lorenzo Poblacion, Tiwi, Albay', 'school_category': 'Private'},
            {'school_list': 'SL Technological College Foundation', 'school_address': 'Legazpi City, Albay', 'school_category': 'Private'},
            {'school_list': 'Republic College of Guinobatan, Inc.', 'school_address': 'G. Alban Street, Guinobatan, Albay', 'school_category': 'Private'},
            {'school_list': 'Tabaco College', 'school_address': '5 Tomas Cabeles Avenue, City of Tabaco, Albay', 'school_category': 'Private'},
            {'school_list': 'Tanchuling College', 'school_address': 'Imperial Court Subdivision, Legazpi City, Albay', 'school_category': 'Private'},
            {'school_list': 'Our Lady of Lourdes College Foundation (OLLCF)', 'school_address': 'Vinzons Ave, Daet, 4600 Camarines Norte', 'school_category': 'Private'},
            {'school_list': 'Microsystems College Foundation, Inc (MCFI)', 'school_address': '2/F Cuaño Bldg., Carlos II St., Daet, Camarines Norte', 'school_category': 'Private'},
            {'school_list': 'Ateneo De Naga University', 'school_address': 'Ateneo Avenue, Naga City, Camarines Sur', 'school_category': 'Private'},
            {'school_list': 'Ceguera Technological College', 'school_address': 'Highway 1, Francia, District IV, Iriga City', 'school_category': 'Private'},
            {'school_list': 'Mariners\' Polytechnic Colleges', 'school_address': 'Panganiban Drive, Naga City, Camarines Sur', 'school_category': 'Private'},
            {'school_list': 'Pili Capital College', 'school_address': 'San Isidro, Pili, Camarines Sur', 'school_category': 'Private'},
            {'school_list': 'University of Nueva Caceres', 'school_address': 'Jaima Hernandez Avenue, Naga City, Camarines Sur', 'school_category': 'Private'},
            {'school_list': 'Worldtech Resources Foundation-Naga City', 'school_address': 'No. 54 Penafrancia Avenue, Naga City, Camarines Sur', 'school_category': 'Private'},
            {'school_list': 'Baguio Central University', 'school_address': 'Bonifacio St., Baguio City', 'school_category': 'Private'},
            {'school_list': 'Baguio City School of Arts & Trades', 'school_address': 'Upper Session Road, Baguio City', 'school_category': 'Public'},
            {'school_list': 'Baguio College of Technology (Formerly BETI College of Technology)', 'school_address': '37 Harrison Rd. 258 Magsaysay Ave., Baguio City 2600', 'school_category': 'Private'},
            {'school_list': 'Keystone College (Formerly Kalos Ma. College)', 'school_address': '#13 Marcos Highway, Bakakeng Central, Baguio City', 'school_category': 'Private'},
            {'school_list': 'Saint Louis University- Baguio', 'school_address': 'Bonifacio St., Baguio City', 'school_category': 'Private'},
            {'school_list': 'STI College-Baguio', 'school_address': 'Private Rd., New Lucban St., Baguio City', 'school_category': 'Private'},
            {'school_list': 'University of Baguio', 'school_address': '77 General Luna Rd., Baguio City', 'school_category': 'Private'},
            {'school_list': 'University of the Cordilleras', 'school_address': 'Upper Harrison Rd., Baguio City', 'school_category': 'Private'},
            {'school_list': 'Lorma Colleges', 'school_address': 'Carlatan, San Fernando City, La Union', 'school_category': 'Private'},
            {'school_list': 'Northern Philippines College for Maritime, Science and Technology', 'school_address': 'National Highway, San Fernando City, La Union', 'school_category': 'Private'},
            {'school_list': 'Osias Educational Foundation', 'school_address': 'Barangay Dr. Camilo Osias, Balaoan, 2517, La Union', 'school_category': 'Private'},
            {'school_list': 'Polytechnic College of La Union', 'school_address': 'San Joaquin Sur, Agoo, La Union', 'school_category': 'Private'},
            {'school_list': 'Saint Louis College-La Union', 'school_address': 'National Hi-way, Lingsat, San Fernando City, La Union', 'school_category': 'Private'},
            {'school_list': 'Sea and Sky College', 'school_address': 'Greenhills Subdivision, San Fernando City, La Union', 'school_category': 'Private'},
            {'school_list': 'South Ilocandia College of Arts and Technology', 'school_address': 'San Eugenio, Aringay, La Union', 'school_category': 'Private'},
            {'school_list': 'Union Christian College', 'school_address': 'Barangay 2, Widdoes Street, San Fernando City, La Union', 'school_category': 'Private'},
            {'school_list': 'AMA Laoag', 'school_address': 'Pacific Building II, Brgy. 18, Don E. Ruiz Street, Laoag City', 'school_category': 'Private'},
            {'school_list': 'Batac Junior College', 'school_address': 'San Marcelino Valdez, Batac Municipality', 'school_category': 'Private'},
            {'school_list': 'Divine Word College of Laoag', 'school_address': 'Gen. Segundo Avenue, Brgy 12, Laoag City, Ilocos Norte', 'school_category': 'Private'},
            {'school_list': 'Juan Luna Memorial Academy', 'school_address': 'Osmena Cor. Parson St. Alogoog, Badoc, Ilocos Norte', 'school_category': 'Private'},
            {'school_list': 'Northwestern University', 'school_address': 'Don Mariano Marcos Avenue, Laoag City, Ilocos Norte', 'school_category': 'Private'},
            {'school_list': 'Luzon College of Science & Technology (Urdaneta) Incorporated', 'school_address': 'Mc Arthur Hi-way, Nancayasan, City of Urdaneta, Pangasinan', 'school_category': 'Private'},
            {'school_list': 'Lyceum of Northern Luzon', 'school_address': 'Mc Arthur Hi-way, San Vicente East, Pangasinan', 'school_category': 'Private'},
            {'school_list': 'Panpacific University North Philippines', 'school_address': 'McArthur Highway, San Vicente, City of Urdaneta, Pangasinan', 'school_category': 'Private'},
            {'school_list': 'Urdaneta City University (formerly City Colleges of Urdaneta)', 'school_address': 'San Vicente West, City of Urdaneta, Pangasinan', 'school_category': 'Public'},
            {'school_list': 'PHINMA - University of Pangasinan', 'school_address': 'Arellano Street, Downtown District, Dagupan, 2400 Pangasinan', 'school_category': 'Private'},
            {'school_list': 'Central College of the North', 'school_address': 'Ugac Hi-way, Tuguegarao City, Cagayan', 'school_category': 'Private'},
            {'school_list': 'Florencio L. Vargas Colleges', 'school_address': 'Corner Blumentritt and Gonzaga Streets, Abulug, Cagayan', 'school_category': 'Private'},
            {'school_list': 'International School of Asia and the Pacific', 'school_address': 'Alimannao Hills, Peñablanca, Cagayan', 'school_category': 'Private'},
            {'school_list': 'Medical Colleges of Northern Philippines', 'school_address': 'Alimannao Hills, Peñablanca, Cagayan', 'school_category': 'Private'},
            {'school_list': 'Phil. Law Enforcement College', 'school_address': 'Patria Building Corner Gomez and Rizal Streets, Tuguegarao City (Capital), Cagayan', 'school_category': 'Private'},
            {'school_list': 'Superior College of Tuguegarao', 'school_address': 'Tuguegarao City, Cagayan', 'school_category': 'Private'},
            {'school_list': 'TESDA Region II', 'school_address': 'Carig Norte, Tuguegarao City, Cagayan', 'school_category': 'Public'},
            {'school_list': 'University of Cagayan Valley (Formerly Cagayan Colleges Tuguegarao)', 'school_address': 'Don Matias P. Perez Bldg., College Avenue, Tuguegarao City, Cagayan', 'school_category': 'Private'},
            {'school_list': 'University of St. Louis Tuguegarao', 'school_address': 'Mabini Street, Tuguegarao City, Cagayan', 'school_category': 'Private'},
            {'school_list': 'St. Paul University', 'school_address': '', 'school_category': 'Private'},
            {'school_list': 'PHINMA - Araullo University', 'school_address': 'AH26, Cabanatuan City, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'College for Research and Technology-Cabanatuan City', 'school_address': 'Beedle St., Padre Burgos, Cabanatuan City, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Dr. Gloria D. Lacson Foundation Colleges - Nueva Ecija', 'school_address': 'National Highway, Castellano, San Leonardo, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Good Samaritan Colleges', 'school_address': 'Burgos Avenue, Cabanatuan City, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Holy Cross College', 'school_address': 'Sta. Rosa, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Manuel V. Gallego Foundation Colleges', 'school_address': 'Zulueta St., Cabanatuan City, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Midway Maritime Foundation', 'school_address': '10 Bitas, Maharlika Highway, Bitas, Cabanatuan City, Nueva Ecija', 'school_category': 'Private'},
            {'school_list': 'Nueva Ecija University of Science and Technology', 'school_address': 'Brgy. Sumacab Este, Cabanatuan City, Nueva Ecija', 'school_category': 'Public'},
            {'school_list': 'Isabela Colleges of Arts and Technology', 'school_address': 'Tagaran, Cauyan City, Isabela', 'school_category': 'Private'},
            {'school_list': 'Our Lady of the Pillar College', 'school_address': 'Cauyan City, Isabela', 'school_category': 'Private'},
            {'school_list': 'St. Ferdinand College', 'school_address': 'Sta. Ana, Ilagan, Isabela', 'school_category': 'Private'},
            {'school_list': 'St. Mary\'s University', 'school_address': 'Bayombong, Nueva Vizcaya', 'school_category': 'Private'},
            {'school_list': 'Baliuag University', 'school_address': 'Gil Carlos Street, Baliuag, Bulacan', 'school_category': 'Private'},
            {'school_list': 'Bulacan Agricultural State College', 'school_address': 'Pinaod, San Ildefonso, Bulacan', 'school_category': 'Public'},
            {'school_list': 'Bulacan State University', 'school_address': 'McArthur Hi-way, City of Malolos, Bulacan', 'school_category': 'Public'},
            {'school_list': 'Colegio De San Pascual Baylon', 'school_address': 'Pag-asa, Obando, Bulacan', 'school_category': 'Private'},
            {'school_list': 'Dr. Yanga\'s Colleges', 'school_address': 'Macarthur Highway, Wakas, Bocaue, Bulacan', 'school_category': 'Private'},
            {'school_list': 'Fernandez College of Arts and Technology', 'school_address': 'Gil Carlos Street, Baliuag, Bulacan', 'school_category': 'Private'},
            {'school_list': 'STI College-Malolos', 'school_address': 'McArthur Hi-way, City of Malolos, Bulacan', 'school_category': 'Private'},
            {'school_list': 'STI College-Sta. Maria', 'school_address': 'A Building, Poblacion, Santa Maria, Bulacan', 'school_category': 'Private'},
            {'school_list': 'Trinitas School', 'school_address': '3A Jupiter St., Phase II Sto. Niño, City of Meycauayan, Bulacan', 'school_category': 'Private'},
            {'school_list': 'Camiling Colleges', 'school_address': 'Gomez Street, Camiling, Tarlac', 'school_category': 'Private'},
            {'school_list': 'CIT Colleges', 'school_address': 'Burgos Street, Paniqui, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Central Luzon Doctors\' Hospital Educational Institution', 'school_address': 'Hospital Drive, San Vicente, Tarlac City, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Interworld College of Technology Foundation', 'school_address': 'Brgy. Tibag, Tarlac City', 'school_category': 'Private'},
            {'school_list': 'Interworld Colleges Foundation Incorporated-Paniqui', 'school_address': 'Burgos St., Paniqui, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Saint Augustine Colleges Foundation', 'school_address': '3rd flr. CEC Building, Bugos St. Paniqui Tarlac', 'school_category': 'Private'},
            {'school_list': 'Saint Paul College of Technology', 'school_address': '3/F Cedasco Bldg., Paniqui, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Saint Rose College Educational Foundation', 'school_address': 'McArthur Highway, Barangay Samput, Paniqui, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Tarlac City Colleges', 'school_address': '2nd Flr BSQ Bldg., F. Tañedo St., St. Vincent Square,. San Vicente, Tarlac City, Tarlac', 'school_category': 'Private'},
            {'school_list': 'Tarlac College of Agriculture', 'school_address': 'Malacampa, Camiling, Tarlac', 'school_category': 'Public'},
            {'school_list': 'Angeles University Foundation', 'school_address': 'Macarthur Highway, Angeles City, Pampanga', 'school_category': 'Private'},
            {'school_list': 'Don Bosco Academy', 'school_address': 'Mabiga, Mabalacat, Pampanga', 'school_category': 'Private'},
            {'school_list': 'Holy Angel University', 'school_address': 'Sto. Rosario Street, Angeles City, Pampanga', 'school_category': 'Private'},
            {'school_list': 'J.F. Kuzma School', 'school_address': '133 Arayat Clarkview, Balibago, Angeles City', 'school_category': 'Private'},
            {'school_list': 'Jocson College', 'school_address': '1st St. Balibago, Angeles City', 'school_category': 'Private'},
            {'school_list': 'Jose C Feliciano College', 'school_address': 'Dau Expressway, Dau, Mabalacat, Pampanga', 'school_category': 'Private'},
            {'school_list': 'Saint Anthony System', 'school_address': 'Dau, Mabalacat, Pampanga', 'school_category': 'Private'},
            {'school_list': 'System Plus College', 'school_address': 'McArthur Highway, Balibago, Angeles City', 'school_category': 'Private'},
            {'school_list': 'De La Salle - Dasmariñas', 'school_address': 'DBB-B Dasmariñas, Cavite', 'school_category': 'Private'},
            {'school_list': 'Imus Institute', 'school_address': 'Nueno Avenue, Imus, Cavite', 'school_category': 'Private'},
            {'school_list': 'Olivarez College', 'school_address': 'E. Aguinaldo Highway, Brgy., San Jose, Tagaytay City, Cavite', 'school_category': 'Private'},
            {'school_list': 'Rogationist College', 'school_address': 'Km 52 Aguinaldo Highway, Lalaan 2, Silang, Cavite', 'school_category': 'Private'},
            {'school_list': 'Saint Dominic College of Asia', 'school_address': 'St. Dominic Complex, Emilio Aguinaldo Highway, Bacoor, Cavite', 'school_category': 'Private'},
            {'school_list': 'San Sebastian College-Recoletos de Cavite', 'school_address': 'Manila Blvd., Sta. Cruz, Cavite City, Cavite', 'school_category': 'Private'},
            {'school_list': 'Western Colleges', 'school_address': 'Capt. C. Nazareno Street, Naic, Cavite', 'school_category': 'Private'},
            {'school_list': 'Alpha Centauri Educational System', 'school_address': 'Km. 18, Diversion Road, Kayang Dupay, Lucena City', 'school_category': 'Private'},
            {'school_list': 'Bwest College', 'school_address': 'Brgy. 1, Lucena City, Quezon City', 'school_category': 'Private'},
            {'school_list': 'Calayan Educational Foundation', 'school_address': 'Red V, Lucena City, Quezon', 'school_category': 'Private'},
            {'school_list': 'Columbus College', 'school_address': 'Lucena City (Capital), Quezon', 'school_category': 'Private'},
            {'school_list': 'Inter-Global College Foundation, Inc', 'school_address': 'Brgy. Bocohan, Lucena City, Quezon', 'school_category': 'Private'},
            {'school_list': 'Manuel S. Enverga University Foundation-Lucena', 'school_address': 'University Site, Lucena City, Quezon', 'school_category': 'Private'},
            {'school_list': 'Maryhill College', 'school_address': 'Ciudad Maharlika Subd., Iyam, Lucena City (Capital), Quezon', 'school_category': 'Private'},
            {'school_list': 'Sacred Heart College of Lucena', 'school_address': '#1 Merchan Street, Lucena City, Quezon', 'school_category': 'Private'},
            {'school_list': 'Saint Anne College of Lucena', 'school_address': 'Diversion Road, Bgy. Gulang-Gulang, Lucena City, Lucena City', 'school_category': 'Private'},
            {'school_list': 'Batangas College of Arts and Science , Inc.', 'school_address': 'Banaybanay, Concepcion, Lipa City, Batangas', 'school_category': 'Private'},
            {'school_list': 'De La Salle Lipa', 'school_address': 'J.P. Laurel National Highway Lipa City 4217', 'school_category': 'Private'},
            {'school_list': 'Holy Trinity School of Padre Garcia Batangas, Inc', 'school_address': 'V. Templo, Brgy. IV, Mataas na Kahoy, Batangas', 'school_category': 'Private'},
            {'school_list': 'Lipa City Colleges', 'school_address': '10 G.A. Solis Street, Lipa City, Batangas', 'school_category': 'Private'},
            {'school_list': 'First Asia Institute of Technology & Humanities (FAITH Colleges)', 'school_address': 'Pres. J.P. Laurel Highway, Tanauan, Batangas', 'school_category': 'Private'},
            {'school_list': 'Marian Learning Center and Science High Shool, Inc.', 'school_address': 'Brgy. Alangilan, Batangas City', 'school_category': 'Private'},
            {'school_list': 'Holy Trinity University', 'school_address': 'Quezon Street, Puerto Princesa City, Palawan', 'school_category': 'Private'},
            {'school_list': 'Palawan Hope Christian School', 'school_address': 'Manalo Extension, Brgy. Milagrosa, Puerto Princesa, Palawan', 'school_category': 'Private'},
            {'school_list': 'Palawan Polytechnic College', 'school_address': 'Manalo Extension, Puerto Princesa City, Palawan', 'school_category': 'Private'},
            {'school_list': 'Palawan Technological College', 'school_address': '245 Malvar St., Puerto Princesa City, Palawan', 'school_category': 'Private'},
            {'school_list': 'Salve Regina School', 'school_address': 'Miraflores Cmd. Purok United Home Owners Brgy Tiniguiban PPC', 'school_category': 'Private'},
            {'school_list': 'Colegio de San Juan de Letran Bataan', 'school_address': 'Abucay, Bataan', 'school_category': 'Private'},
            {'school_list': 'La Salle College-Antipolo', 'school_address': '1985 La Salle Ave., Town & Country Heights, Brgy. San Luis, Antipolo City', 'school_category': 'Private'},
            {'school_list': 'Asian School of Hospitality and Arts', 'school_address': 'Hollywood Hills, Sumulong Highway, Antipolo City', 'school_category': 'Private'},
            {'school_list': 'Cabalum Western College', 'school_address': 'Iznart Street, Barangay Danao, City Proper, Iloilo City, 5000 Iloilo', 'school_category': 'Private'},
            {'school_list': "Iloilo Doctor's College", 'school_address': 'West Avenue, Molo, Iloilo City', 'school_category': 'Private'},
            {'school_list': 'Iloilo Merchant Marine School', 'school_address': 'Brgy. Cabugao Sur, Pavia, Iloilo', 'school_category': 'Private'},
            {'school_list': 'John B Lacson Foundation (Arevalo), Inc.', 'school_address': 'JBLCFAI, Arevalo, Sto. Niño Sur, Arevalo, Iloilo City', 'school_category': 'Private'},
            {'school_list': 'St. Paul University of Iloilo', 'school_address': 'Gen. Luna St., Iloilo City', 'school_category': 'Private'},
            {'school_list': 'University of Iloilo', 'school_address': 'Rizal St., La Paz, Iloilo City', 'school_category': 'Private'},
            {'school_list': 'Colegio de Santa Catalina de Alejandria', 'school_address': 'Hibbard Ave., Dumaguete City', 'school_category': 'Private'},
            {'school_list': 'Foundation University', 'school_address': 'Dr. Miciano Rd., Dumaguete City', 'school_category': 'Private'},
            {'school_list': 'Negros Oriental State University', 'school_address': 'Kagawasan Avenue, Dumaguete City, Negros Oriental', 'school_category': 'Public'},
            {'school_list': 'St. Paul University of Dumaguete', 'school_address': 'North Rd., Bantayan, Dumaguete City', 'school_category': 'Private'},
            {'school_list': 'Villaflores College', 'school_address': 'Tanjay, Negros Oriental', 'school_category': 'Private'},
            {'school_list': 'Bago City College', 'school_address': 'Bago City, Negros Occidental', 'school_category': 'Public'},
            {'school_list': 'Central Philippines Adventist College', 'school_address': 'Alegria, Murcia, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'Colegio de Sta. Ana de Victorias Inc.', 'school_address': 'Osmeña Ave., Victorias City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'John B Lacson Foundation - Bacolod', 'school_address': 'Bacolod City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'Kabankalan Catholic College', 'school_address': 'Kabankalan City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'La Consolacion College', 'school_address': 'Bacolod City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'Riverside College', 'school_address': 'Bacolod City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'University of Negros Occidental Recoletos', 'school_address': 'P.O. Box 214, Lizares Avenue Bacolod City Negros Occidental Philippines 6100', 'school_category': 'Private'},
            {'school_list': 'University of Saint La Salle', 'school_address': 'Bacolod City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'West Negros University', 'school_address': 'Bacolod City, Negros Occidental', 'school_category': 'Private'},
            {'school_list': 'Cebu Institute of Medicine', 'school_address': '79 F. Ramos St., corner Ranudo St., Cebu City', 'school_category': 'Private'},
            {'school_list': 'Salazar Colleges of Science & Institute of Technology', 'school_address': 'N. Bacalso Avenue, Cebu City', 'school_category': 'Private'},
            {'school_list': 'University of Cebu', 'school_address': 'Sankiangco St., Cebu City', 'school_category': 'Private'},
            {'school_list': 'University of San Jose Recoletos', 'school_address': 'Magallanes St., Cebu City', 'school_category': 'Private'},
            {'school_list': 'Cristal-e College', 'school_address': 'Ma. Clara St., Tagbilaran', 'school_category': 'Private'},
            {'school_list': 'Holy Name University', 'school_address': 'Lesage and Gallares Sts., Tagbilaran', 'school_category': 'Private'},
            {'school_list': 'Holy Trinity School Foundation', 'school_address': 'Upper Mansasa, Tagbilaran City', 'school_category': 'Private'},
            {'school_list': 'Tagbilaran Grace Christian School', 'school_address': 'Airport side, Tagbilaran City', 'school_category': 'Private'},
            {'school_list': 'University of Bohol', 'school_address': 'Dr. Cecilio Putong St., Tagbilaran City', 'school_category': 'Private'},
            {'school_list': 'Asian Development Foundation College', 'school_address': 'P. Burgos St., Tacloban City', 'school_category': 'Private'},
            {'school_list': 'Colegio De La Salle Foundation de Tacloban', 'school_address': 'Magsaysay Boulevard, Tacloban City', 'school_category': 'Private'},
            {'school_list': 'Doña Remedios Trinidad Romualdez Medical Foundation, Inc.', 'school_address': 'Calanipawan Road, Sagkahan, Tacloban City', 'school_category': 'Private'},
            {'school_list': 'Dr. Vicente Orestes Romualdez Educational Foundation, Inc.', 'school_address': 'Calanipawan Road, Sagkahan, Tacloban City', 'school_category': 'Private'},
            {'school_list': 'Eastern Visayas State University', 'school_address': 'Salazar St., Quarry District, Tacloban City', 'school_category': 'Public'},
            {'school_list': 'Holy Virgin of Salvacion Foundation College, Inc.', 'school_address': 'Burayan, San Jose, Tacloban City', 'school_category': 'Private'},
            {'school_list': 'J.E Mondejar Computer College', 'school_address': 'Brgy. 71, Naga-naga, Tacloban City', 'school_category': 'Private'},
            {'school_list': 'Leyte Colleges', 'school_address': 'Paterno St., Tacloban City', 'school_category': 'Private'},
            {'school_list': 'La Miglarosa Academy', 'school_address': 'National Highway, Calbayog City, 7100 Samar', 'school_category': 'Private'},
            {'school_list': 'Samar College', 'school_address': 'Mabini Avenue, Catbalogan, Samar', 'school_category': 'Private'},
            {'school_list': 'Ateneo de Zamboanga University', 'school_address': 'La Purisma St., Zamboanga City', 'school_category': 'Private'},
            {'school_list': 'Computer Technologies Institute', 'school_address': 'Baliwasan, Chico, Zamboanga City', 'school_category': 'Private'},
            {'school_list': 'Dipolog City Institute of Technology', 'school_address': 'Dapitan Road, Dipolog City, Zamboanga del Norte', 'school_category': 'Private'},
            {'school_list': 'Mein College', 'school_address': 'San Jose, Gusu, Zamboanga City', 'school_category': 'Private'},
            {'school_list': 'Southern City College', 'school_address': 'Pilar St., Zamboanga City', 'school_category': 'Private'},
            {'school_list': 'Universidad De Zamboanga', 'school_address': 'Don Toribio St, Zamboanga (City Campus)', 'school_category': 'Private'},
            {'school_list': 'Eastern Mindanao College of Technology', 'school_address': 'Brosas Street, San Jose, Pagadian City, Zamboanga del Sur', 'school_category': 'Private'},
            {'school_list': 'Medina College-Pagadian City', 'school_address': 'Bulatok District, Pagadian City, Zamboanga del Sur', 'school_category': 'Private'},
            {'school_list': 'Pagadian Capitol College', 'school_address': 'Rizal Avenue, Tuburan District, Pagadian City, Zamboanga del Sur', 'school_category': 'Private'},
            {'school_list': 'Southern Mindanao College', 'school_address': 'Jamisola Street, Sta. Lucia District, Pagadian City, Zamboanga del Sur', 'school_category': 'Private'},
            {'school_list': 'PHINMA - Cagayan de Oro College', 'school_address': 'Max Y. Suniel St, Cagayan de Oro, 9000 Misamis Oriental', 'school_category': 'Private'},
            {'school_list': 'Don Mariano Canoy Colleges', 'school_address': 'Eagle St., San Isidro Road, Kauswagan, Cagayan de Oro City', 'school_category': 'Private'},
            {'school_list': 'Golden Heritage Polytechnic College', 'school_address': 'Zone 4, Vamenta Blvd., Carmen, Cagayan de Oro City', 'school_category': 'Private'},
            {'school_list': 'Mindanao University of Science & Technology', 'school_address': 'National Highway, Lapasan, Cagayan de Oro City', 'school_category': 'Public'},
            {'school_list': 'Monark Foundation Technical Institute-Cagayan de Oro Branch', 'school_address': 'KM. 3 Kauswagan National Highway, Cagayan de Oro City', 'school_category': 'Private'},
            {'school_list': 'Oro Bible College', 'school_address': '32 Max Suniel St., Carmen Cagayan De Oro City', 'school_category': 'Private'},
            {'school_list': 'Southern de Oro Philippines College', 'school_address': 'Julio Pacana St., Licuan, Cagayan de Oro City', 'school_category': 'Private'},
            {'school_list': 'Xavier University - Ateneo de Cagayan', 'school_address': 'Corrales Avenue, 9000 Cagayan de Oro City', 'school_category': 'Private'},
            {'school_list': 'Assumption College of Davao', 'school_address': 'JP Cabaguio Avenue, Davao City', 'school_category': 'Private'},
            {'school_list': 'Ateneo de Davao University', 'school_address': 'E. Jacinto St. 8000 Davao City', 'school_category': 'Private'},
            {'school_list': 'Christian Colleges of Southeast Asia', 'school_address': 'Tulip Drive Juan Subd., Matina, Davao City', 'school_category': 'Private'},
            {'school_list': 'Davao Doctors College', 'school_address': 'Gen. Malvar St., Davao City 8000', 'school_category': 'Private'},
            {'school_list': 'DMMA College of Southern Philippines', 'school_address': 'Tigatto Road, Buhangin, Davao City', 'school_category': 'Private'},
            {'school_list': 'Ford Academy of the Arts', 'school_address': 'Ladislawa Village, Buhangin, Davao City 8000', 'school_category': 'Private'},
            {'school_list': 'Holy Child College of Davao', 'school_address': 'Jacinto St., Davao City', 'school_category': 'Private'},
            {'school_list': 'John Paul II College of Davao', 'school_address': 'Ecoland Drive, Matina, Davao City', 'school_category': 'Private'},
            {'school_list': 'Joji Ilagan Career Centre Foundation, Inc.', 'school_address': 'Governor Chavez St., Davao City', 'school_category': 'Private'},
            {'school_list': 'Jose Maria College', 'school_address': 'Philippine-Japan Friendship Highway, Catitipan, Davao City', 'school_category': 'Private'},
            {'school_list': 'Intercity College of Science & Technology', 'school_address': '2F Fran Jr. Bldg. JP Laurel Ave, Bajada, Davao City', 'school_category': 'Private'},
            {'school_list': 'MATS College of Technology', 'school_address': 'P. Villanueva St., Agdao, Davao City', 'school_category': 'Private'},
            {'school_list': 'Philippine College of Technology', 'school_address': 'Garden Park Village, Bajada, Davao City', 'school_category': 'Private'},
            {'school_list': 'Rizal Memorial College', 'school_address': 'RMC Gym Campus, Lopez Jaena St., Davao City', 'school_category': 'Private'},
            {'school_list': 'Tecarro College Foundation, Inc', 'school_address': 'Sandawa Road, New Matina, Davao City', 'school_category': 'Private'},
            {'school_list': 'University of Mindanao', 'school_address': 'Bolton St., Davao City', 'school_category': 'Private'},
            {'school_list': 'Arriesgado College Foundation, Inc.', 'school_address': '201 Bonifacio St., Tagum City, Davao del Norte', 'school_category': 'Private'},
            {'school_list': 'Assumpta School of Tagum', 'school_address': 'Mankilam, Tagum City, Davao del Norte', 'school_category': 'Private'},
            {'school_list': 'Davao Winchester Colleges, Inc.', 'school_address': 'Esperanza Bldg., F.D. Road #4, Santo Tomas, Davao del Norte', 'school_category': 'Private'},
            {'school_list': 'North Davao College - Tagum Foundation', 'school_address': 'Apokon Road, Tagum City, Davao del Norte', 'school_category': 'Private'},
            {'school_list': 'Butuan City College', 'school_address': 'Montilla Blvd, Butuan City', 'school_category': 'Private'},
            {'school_list': 'Fr. Saturnino Urios University', 'school_address': 'JC Aquino Ave, Butuan City', 'school_category': 'Private'},
            {'school_list': 'Holy Child College of Butuan', 'school_address': '2nd St., Guingona Subd, Butuan City', 'school_category': 'Private'},
            {'school_list': 'New Northern Mindanao Colleges', 'school_address': 'Atega St, Cabadbaran, Agusan Del Norte', 'school_category': 'Private'},
            {'school_list': 'St. Paul University - Surigao', 'school_address': 'Rizal St., Surigao City', 'school_category': 'Private'},
            {'school_list': 'King\'s College of Isulan', 'school_address': 'Kalawag Extension, Isulan, Sultan Kudarat', 'school_category': 'Private'},
            {'school_list': 'Sultan Kudarat Educational Institution', 'school_address': '#25 National Highway, Tacurong City', 'school_category': 'Private'},
            {'school_list': 'Iligan Capitol College', 'school_address': 'Roxas Street, Mahayahay, Iligan City, Lanao del Sur', 'school_category': 'Private'},
            {'school_list': 'Lyceum of Iligan Foundation', 'school_address': 'Corpus Christi Village, Tubod, Iligan City, Lanao del Norte', 'school_category': 'Private'},
            {'school_list': 'Adventist Medical Center College-Iligan (Formerly Mindanao Sanitarium and Hospital College)', 'school_address': 'San Miguel, Iligan City', 'school_category': 'Private'},
            {'school_list': 'St. Michael\'s College', 'school_address': 'Quezon Avenue, Iligan City, Lanao del Norte', 'school_category': 'Private'},
            {'school_list': "St. Peter's College", 'school_address': 'Sabayle, Iligan City', 'school_category': 'Private'},
            {'school_list': 'Holy Trinity College', 'school_address': 'Fiscal Daprosa Avenue, General Santos City 9500', 'school_category': 'Private'},
            {'school_list': 'Mindanao Polytechnic College', 'school_address': 'Crossing Makar, Labangal, Gen. Santos City', 'school_category': 'Private'},
            {'school_list': 'Notre Dame of Dadiangas University', 'school_address': 'Marist Avenue, General Santos City', 'school_category': 'Private'},
            {'school_list': 'Ramon Magsaysay Memorial College', 'school_address': 'Pioneer Avenue, General Santos City', 'school_category': 'Private'},
            {'school_list': 'Goldenstate College', 'school_address': '', 'school_category': 'Private'},
            {'school_list': 'Green Valley College Foundation', 'school_address': 'Km 2 Gen. Santos Drive, Koronadal City', 'school_category': 'Private'},
            {'school_list': "King's College of Marbel", 'school_address': 'Brgy. Morales, Koronadal City', 'school_category': 'Private'},
            {'school_list': 'Notre Dame of Marbel University', 'school_address': 'Alunan Avenue, Koronadal City', 'school_category': 'Private'},
            {'school_list': 'Regency Polytechnic College', 'school_address': 'Lower Balmores-Paredes St., Brgy. GPS, Koronadal City', 'school_category': 'Private'},
            {'school_list': 'Cotabato City Polytechnic College', 'school_address': 'Sinsuat Ave., Cotabato City 9600', 'school_category': 'Private'},
            {'school_list': 'Headstart College of Cotabato', 'school_address': 'Datu Osman Mampen Bldg., Don Rufino Alonzo St., Cotabato City', 'school_category': 'Private'},
            {'school_list': 'St. Benedict College', 'school_address': 'Bishop Mondeau Avenue, Notre Dame Village, Cotabato City', 'school_category': 'Private'},
            {'school_list': 'University of Perpetual Help System', 'school_address': 'UPHS, Alabang-Zapote Road, Pamplona, Las Piñas City', 'school_category': 'Private'},
            {'school_list': 'Informatics College', 'school_address': '108 Informatics College Bldg., Orchard Road, Eastwood Bagumbayan, Quezon City', 'school_category': 'Private'},
            {'school_list': 'AMA University Online', 'school_address': 'Maximina St., Villa Arca Subd., Project 8, Quezon City', 'school_category': 'Private'},
            {'school_list': 'ICCT Colleges', 'school_address': '', 'school_category': 'Private'},
            {'school_list': 'Ateneo de Manila University', 'school_address': '', 'school_category': 'Private'},
            {'school_list': 'Ateneo Graduate School of Business', 'school_address': '', 'school_category': 'Private'},
            {'school_list': 'Center for Industrial Technology & Enterprise, Inc', 'school_address': '', 'school_category': 'Private'},
        ]
        for row in rows:
            obj, created = SchoolList.objects.update_or_create(
                school_list=row['school_list'], defaults=row
            )
                
        # Payment Status
        rows = [
                {'status': 'Pending'},
                {'status': 'On Process'},
                {'status': 'Paid'},
                {'status': 'Approved'},

        ]
        for row in rows:
            obj, created = PaymentStatus.objects.update_or_create(
                status=row['status'], defaults=row
            )
            
        self.stdout.write(self.style.SUCCESS('Successfully seeded the database with data'))
