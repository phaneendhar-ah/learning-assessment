from rest_framework import serializers
from .models import City, User, State, Country
from django.db import transaction

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "first_name", "last_name",
            "created_at", "updated_at"
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "password"]

    def create(self, validated_data):
        user = User(
            username=validated_data["username"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            email = validated_data.get("username")
        )
        user.set_password(validated_data["password"]) 
        user.save()
        return user

class CitySerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)

    class Meta:
        model = City
        fields = [
            "id",
            "name",
            "city_code",
            "population",
            "num_of_adult_males",
            "num_of_adult_females",
        ]

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("City name cannot be empty.")
        return value.strip()

    def validate(self, data):
        # population must be > sum of adult males and females
        population = data.get("population")
        males = data.get("num_of_adult_males", 0)
        females = data.get("num_of_adult_females", 0)
        if population is None:
            raise serializers.ValidationError({"population": "Population is required."})
        if population <= (males + females):
            raise serializers.ValidationError(
                "Population must be greater than the sum of adult males and females."
            )
        return data

    def _unique_within_state_check(self, state, name, city_code, instance=None):
        qs = City.objects.filter(my_state=state)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.filter(name__iexact=name).exists():
            raise serializers.ValidationError({"name": "City with this name already exists in the state."})
        if qs.filter(city_code__iexact=city_code).exists():
            raise serializers.ValidationError({"city_code": "City code must be unique within the state."})

    def create(self, validated_data):
        state = self.context.get("my_state")
        user = self.context["request"].user
        self._unique_within_state_check(state, validated_data["name"], validated_data["city_code"])
        return City.objects.create(my_user=user, my_state=state, **validated_data)

    def update(self, instance, validated_data):
        # validate uniqueness in the state scope
        state = instance.my_state
        self._unique_within_state_check(state, validated_data.get("name", instance.name), validated_data.get("city_code", instance.city_code), instance=instance)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        return instance


class StateSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    cities = CitySerializer(many=True, required=False)

    class Meta:
        model = State
        fields = ["id", "name", "cities"]

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("State name cannot be empty.")
        return value.strip()

    def _unique_within_country_check(self, country, name, instance=None):
        qs = State.objects.filter(my_country=country)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.filter(name__iexact=name).exists():
            raise serializers.ValidationError({"name": "State with this name already exists in the country."})

    def create(self, validated_data):
        # country must be set by caller
        country = self.context.get("my_country")
        user = self.context["request"].user
        cities_data = validated_data.pop("cities", [])
        self._unique_within_country_check(country, validated_data["name"])
        state = State.objects.create(my_user=user, my_country=country, **validated_data)

        # create cities
        for city_data in cities_data:
            city_serializer = CitySerializer(data=city_data, context={"request": self.context["request"], "my_state": state})
            city_serializer.is_valid(raise_exception=True)
            city_serializer.save()
        return state

    def update(self, instance, validated_data):
        # If cities provided we will replace existing cities with provided list
        cities_data = validated_data.pop("cities", None)
        self._unique_within_country_check(instance.my_country, validated_data.get("name", instance.name), instance=instance)

        instance.name = validated_data.get("name", instance.name)
        instance.save()

        if cities_data is not None:
            # Replace cities
            instance.cities.all().delete()
            for city_data in cities_data:
                city_serializer = CitySerializer(data=city_data, context={"request": self.context["request"], "my_state": instance})
                city_serializer.is_valid(raise_exception=True)
                city_serializer.save()
        return instance


class CountrySerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)
    states = StateSerializer(many=True, required=False)

    class Meta:
        model = Country
        fields = [
            "id",
            "name",
            "country_code",
            "phone_code",
            "gst_code",
            "curr_symbol",
            "states",
        ]

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Country name cannot be empty.")
        return value.strip()

    def validate_country_code(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Country code cannot be empty.")
        return value.strip().upper()

    def validate_phone_code(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Phone code cannot be empty.")
        return value.strip()

    def validate_gst_code(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("GST code cannot be empty.")
        return value.strip()

    def validate(self, data):
        # check global uniqueness for country_code / phone_code / gst_code
        # For updates, exclude current instance
        country_instance = getattr(self, "instance", None)
        if "country_code" in data:
            qs = Country.objects.filter(country_code__iexact=data["country_code"])
            if country_instance:
                qs = qs.exclude(pk=country_instance.pk)
            if qs.exists():
                raise serializers.ValidationError({"country_code": "Country code must be unique."})

        if "phone_code" in data:
            qs = Country.objects.filter(phone_code__iexact=data["phone_code"])
            if country_instance:
                qs = qs.exclude(pk=country_instance.pk)
            if qs.exists():
                raise serializers.ValidationError({"phone_code": "Phone code must be unique."})

        if "gst_code" in data:
            qs = Country.objects.filter(gst_code__iexact=data["gst_code"])
            if country_instance:
                qs = qs.exclude(pk=country_instance.pk)
            if qs.exists():
                raise serializers.ValidationError({"gst_code": "GST code must be unique."})

        return data

    @transaction.atomic
    def create(self, validated_data):
        states_data = validated_data.pop("states", [])
        user = self.context["request"].user

        # create country
        country = Country.objects.create(my_user=user, **validated_data)

        # create states (with cities handled inside StateSerializer)
        for state_data in states_data:
            state_serializer = StateSerializer(
                data=state_data,
                context={"request": self.context["request"], "my_country": country},
            )
            state_serializer.is_valid(raise_exception=True)
            state_serializer.save()

        return country

    @transaction.atomic
    def update(self, instance, validated_data):
        states_data = validated_data.pop("states", None)

        instance.name = validated_data.get("name", instance.name)
        instance.country_code = validated_data.get("country_code", instance.country_code)
        instance.phone_code = validated_data.get("phone_code", instance.phone_code)
        instance.gst_code = validated_data.get("gst_code", instance.gst_code)
        instance.curr_symbol = validated_data.get("curr_symbol", instance.curr_symbol)
        instance.save()

        if states_data is not None:
            instance.states.all().delete()
            for state_data in states_data:
                state_serializer = StateSerializer(data=state_data, context={"request": self.context["request"], "my_country": instance})
                state_serializer.is_valid(raise_exception=True)
                state_serializer.save()
        return instance
