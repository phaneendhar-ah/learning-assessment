from django.db import migrations
import random


def assign_random_user(apps, schema_editor):
    User = apps.get_model('user_exercise', 'User')
    Country = apps.get_model('user_exercise', 'Country')

    users = list(User.objects.all())
    if not users:
        return 

    countries_to_update = []
    for country in Country.objects.iterator(batch_size=300): 
        country.my_user = random.choice(users)
        countries_to_update.append(country)

    Country.objects.bulk_update(countries_to_update, ['my_user'], batch_size=300)

class Migration(migrations.Migration):

    dependencies = [
        ('user_exercise', '0002_user'),
    ]

    operations = [
        migrations.RunPython(assign_random_user, reverse_code=migrations.RunPython.noop),
    ]
