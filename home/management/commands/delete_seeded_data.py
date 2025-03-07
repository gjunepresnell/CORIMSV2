from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import connection
from home.models import *

class Command(BaseCommand):
    help = 'Delete the seeded dummy data from the database'

    def reset_auto_increment(self, model):
        """
        Reset auto-increment for a given model's table.
        """
        with connection.cursor() as cursor:
            table_name = model._meta.db_table
            cursor.execute(f'ALTER SEQUENCE {table_name}_id_seq RESTART WITH 1')
            
    def handle(self, *args, **kwargs):
        # Delete the created Options
        # Option.objects.all().delete()

        # Delete the created Profiles
        # Profile.objects.all().delete()

        # Delete the created BOS
        BOS.objects.all().delete()

        # Delete the created Offices
        Office.objects.all().delete()

        # Delete the created Ranks
        Rank.objects.all().delete()
                

        # Delete all users except the superuser
        # User.objects.all().delete()
        
        # users = User.objects.exclude(is_superuser=True)
        # user_count = users.count()
        # usernames = users.values_list('username', flat=True)
        # users.delete()
        
        # Reset auto-increment counters
        for model in [Profile, BOS, Office, Rank,]:
            self.reset_auto_increment(model)

        self.stdout.write(self.style.SUCCESS('Successfully deleted the seeded dummy data from the database'))
