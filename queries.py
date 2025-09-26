import os, django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "user_exercise.settings")
django.setup()

from user_exercise.models import User, Country, State, City

from django.db.models import Min, Max


user_instance = User.objects.first() 


# Insert a single Country
country = Country.objects.create(
    my_user=user_instance,
    name="IndiaPS",
    country_code="II",
    phone_code="+8",
    curr_symbol="₹A"
)


print(country, "country--instance")


# Insert a single State
state = State.objects.create(
    my_country=country,
    state_code="TSP",
    name="Tela",
    gst_code="39"
)



print(state, "state--instance")


# Insert a single City
city = City.objects.create(
    my_state=state,
    name="Hyderabad",
    city_code="HYD",
    population=10000000,
    num_of_adult_males=5200000,
    num_of_adult_females=4800000
)


print(city, "city--instance")


countries = [
    Country(
        my_user=user_instance,
        name="USA",
        country_code="US",
        phone_code="+16",
        curr_symbol="*"
    ),
    Country(
        my_user=user_instance,
        name="Canada",
        country_code="CA",
        phone_code="+167",
        curr_symbol="C$"
    )
]
Country.objects.bulk_create(countries)

# Bulk insert States
states = [
    State(my_country=country, state_code="KA", name="Karnataka", gst_code="29"),
    State(my_country=country, state_code="MH", name="Maharashtra", gst_code="27"),
]
State.objects.bulk_create(states)

# Bulk insert Cities
cities = [
    City(my_state=state, name="Bangalore", city_code="BLR", population=8500000, num_of_adult_males=4300000, num_of_adult_females=4200000),
    City(my_state=state, name="Pune", city_code="PUN", population=6000000, num_of_adult_males=3100000, num_of_adult_females=2900000),
]
City.objects.bulk_create(cities)


countries = Country.objects.all()
for c in countries:
    if c.country_code == "IN":
        c.curr_symbol = "INR"
    elif c.country_code == "US":
        c.curr_symbol = "USD"
Country.objects.bulk_update(countries, ["curr_symbol"])


states = State.objects.filter(my_country=country)
for s in states:
    s.name = s.name.upper()
State.objects.bulk_update(states, ["name"])



cities = City.objects.all()
for city in cities:
    city.population += 1000  # increment
City.objects.bulk_update(cities, ["population"])


countries = Country.objects.prefetch_related("states__cities").all()
for country in countries:
    print(country.name)
    for state in country.states.all():
        print("  ", state.name)
        for city in state.cities.all():
            print("    ", city.name)


state_instance = State.objects.get(state_code="TSP")
cities = City.objects.filter(my_state=state_instance)


country_instance = Country.objects.get(country_code="IND")
states = State.objects.filter(my_country=country_instance)


cities = City.objects.filter(my_state__my_country__name="India")


min_city = City.objects.filter(my_state__my_country__name="India").order_by("population").first()

max_city = City.objects.filter(my_state__my_country__name="India").order_by("-population").first()

agg = City.objects.filter(my_state__my_country__name="India").aggregate(
    min_pop=Min("population"),
    max_pop=Max("population")
)

print(min_city, "min_city")

print(max_city, "max_city")

print(agg, "agg")

