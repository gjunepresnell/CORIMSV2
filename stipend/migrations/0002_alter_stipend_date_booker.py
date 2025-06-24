from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('stipend', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='stipend',
            name='date_booker',
            field=models.DateField(blank=True, default=None, null=True, verbose_name='Date Booker'),
        ),
    ]
