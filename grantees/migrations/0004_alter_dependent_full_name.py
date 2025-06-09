from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('grantees', '0003_alter_granteeprofile_grantee_status_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='dependent',
            name='full_name',
            field=models.CharField(blank=True, default=None, max_length=255, null=True, verbose_name='Full Name'),
        ),
    ]
