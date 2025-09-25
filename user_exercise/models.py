from django.db import models
import uuid
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=150, unique=True)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    password = models.CharField(max_length=128)
    email = models.EmailField(unique=True)

    def save(self, *args, **kwargs):
        if self.email:
            self.username = self.email
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

    class Meta:
        db_table = "user"

class Country(models.Model):
    """
    Country model:
    - Each Country belongs to a user
    - country_code, phone_code, gst_code must be unique globally
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    my_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="countries")
    name = models.CharField(max_length=100)
    country_code = models.CharField(max_length=10, unique=True)
    phone_code = models.CharField(max_length=10, unique=True)
    gst_code = models.CharField(max_length=20, unique=True)
    curr_symbol = models.CharField(max_length=10, blank=True, null=True)

    def __str__(self):
        return self.name


class State(models.Model):
    """
    State model:
    - Belongs to a user and a country
    - State name must be unique within the same country
    """
    my_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="states")
    my_country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name="states")
    name = models.CharField(max_length=100)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        unique_together = ("my_country", "name")  # prevent duplicate state names in a country

    def __str__(self):
        return f"{self.name} ({self.my_country.name})"


class City(models.Model):
    """
    City model:
    - Belongs to a user and a state
    - City name must be unique within a state
    - city_code must also be unique within a state
    - Population must be greater than sum of adult males and females
    """
    my_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="cities")
    my_state = models.ForeignKey(State, on_delete=models.CASCADE, related_name="cities")
    name = models.CharField(max_length=100)
    city_code = models.CharField(max_length=10)
    population = models.PositiveIntegerField()
    num_of_adult_males = models.PositiveIntegerField(default=0)
    num_of_adult_females = models.PositiveIntegerField(default=0)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        unique_together = [
            ("my_state", "name"), 
            ("my_state", "city_code")   
        ]

    def __str__(self):
        return f"{self.name} ({self.my_state.name})"

