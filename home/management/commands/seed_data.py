from django.core.management.base import BaseCommand
from home.models import *
from c4istar.models import *
class Command(BaseCommand):
    help = 'Seed the database with dummy data'

    def handle(self, *args, **kwargs):
        rows = [
            {'office': 'Commander', 'office_name': None, },
            {'office': 'Deputy Commander', 'office_name': None, },
            {'office': 'CS', 'office_name': None, },
            {'office': 'OCSAFP', 'office_name': None, },
            {'office': 'OVCSAFP', 'office_name': None, },
            {'office': 'OTDCSAFP', 'office_name': None, },
            {'office': 'OJ1', 'office_name': None, },
            {'office': 'OJ2', 'office_name': None, },
            {'office': 'OJ3', 'office_name': None, },
            {'office': 'OJ4', 'office_name': None, },
            {'office': 'OJ5', 'office_name': None, },
            {'office': 'OJ6', 'office_name': None, },
            {'office': 'OJ7', 'office_name': None, },
            {'office': 'OJ8', 'office_name': None, },
            {'office': 'OJ9', 'office_name': None, },
            {'office': 'OJ10', 'office_name': None, },
            {'office': 'AFPSM', 'office_name': None, },
            {'office': 'OESPA', 'office_name': None, },
            {'office': 'OLA', 'office_name': None, },
            {'office': 'OSJS', 'office_name': None, },
            {'office': 'OSSSM', 'office_name': None, },
            {'office': 'OTIA', 'office_name': None, },
            {'office': 'OTIG', 'office_name': None, },
            {'office': 'PAO, AFP', 'office_name': None, },
            {'office': 'AFPCC', 'office_name': None, },
        ]

        # Create Offices
        for row in rows:
            obj, created = Office.objects.update_or_create(
                office=row['office'], defaults=row
            )

        # Define Ranks Data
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
        
        # Create or get Rank objects
        for row in rows:
            obj, created = Rank.objects.update_or_create(
                rank=row['rank'], defaults=row
            )
            
        # Create BOS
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
            
        # Create Roles
        rows = [
            {'role':'System Administrator', },
            {'role':'Admin', },
            {'role':'User', },
            {'role':'Viewer', },
        ]
        
        for row in rows:
            obj, created = Role.objects.update_or_create(
                role=row['role'], defaults=row
            )

        rows = [
            {'app_name':'AFPC4ISTAR H1&H2 Compendium Information System', 'app_brand':'AFPC4ISTAR IS', 'app_description':'', 'app_logo':'logo/default-logo.png', 'theme':'dark', 'theme_color':'navy', 'upload_max_size':'5120'},
        ]

        # Create Options
        for row in rows:
            obj, created = Option.objects.update_or_create(
                app_brand=row['app_brand'], defaults=row
            )

        # Create Component
        rows = [
            'Civil Works',
            'ICT',
        ]
        for row in rows:
            obj, created = Component.objects.update_or_create( component=row )

        # Create ModeProcurement
        rows = [
            'Public Bidding',
            'Direct Contracting',
            'Shopping',
            'Negotiated Procurement',
            'Request for Quotation',
            'Emergency Procurement',
            'Repeat Order',            
        ]
        for row in rows:
            obj, created = ModeProcurement.objects.update_or_create( mode=row )

        # Create Contractor
        rows = [
            'Multi-Fold Links, Inc.',
        ]
        for row in rows:
            obj, created = Contractor.objects.update_or_create( name=row )

        # Create Status
        rows = [
            'COMPLETED',
        ]
        for row in rows:
            obj, created = Status.objects.update_or_create( status=row )
            
        self.stdout.write(self.style.SUCCESS('Successfully seeded the database with data'))
