from django.core.management.base import BaseCommand
from home.models import *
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
                {'role': 'Admin'},
                {'role': 'Super Administrator'},
        ]
        for row in rows:
            obj, created = Role.objects.update_or_create(
                role=row['role'], defaults=row
            )

        # Options
        rows = [
            {'app_name':'Certificate of Remittance Information Management System', 'app_brand':'CORIMS', 'app_description':'', 'app_logo':'logo/default-logo.png', 'theme':'dark', 'theme_color':'navy', 'upload_max_size':'5120'},
        ]
        for row in rows:
            obj, created = Option.objects.update_or_create(
                app_brand=row['app_brand'], defaults=row
            )

       

        rows = [
                {'deduction_type': 'Philhealth'},
                {'deduction_type': 'Pag-IBIG - ECIP'},
                {'deduction_type': 'GSIS - PS'},
                {'deduction_type': 'GSIS - GS'},

        ]
        for row in rows:
            obj, created = DeductionType.objects.update_or_create(
                deduction_type=row['deduction_type'], defaults=row
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully seeded the database with data'))
