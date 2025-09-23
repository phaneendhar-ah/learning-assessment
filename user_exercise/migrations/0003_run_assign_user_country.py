from django.db import migrations, models
import uuid
import random

def assign_random_user(apps, schema_editor):
    Country = apps.get_model('user_exercise', 'Country')
    User = apps.get_model('user_exercise', 'User')
    users = list(User.objects.all())
    countries = list(Country.objects.all())
    for user in users:
        country = random.choice(countries)
        user.country = country
        user.save()

class Migration(migrations.Migration):

    dependencies = [
        ('user_exercise', '0002_user'),
    ]

    operations = [
        migrations.RunPython(assign_random_user, reverse_code=migrations.RunPython.noop)
    ]
