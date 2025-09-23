from rest_framework import serializers
from .models import City, User, State, Country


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

class CountrySerializer(serializers.ModelSerializer):
    """
    Serializer for Country model
    """
    class Meta:
        model = Country
        fields = ["id", "name", "country_code", "phone_code", "gst_code", "curr_symbol"]

    def create(self, validated_data):
        # Ensure the logged-in user is attached when creating a country
        validated_data["my_user"] = self.context["request"].user
        return super().create(validated_data)

class StateSerializer(serializers.ModelSerializer):
    """
    Serializer for State model
    - Includes country name and owner name as SerializerMethodFields
    """
    my_country__name = serializers.SerializerMethodField()
    my_country__my_user__name = serializers.SerializerMethodField()

    class Meta:
        model = State
        fields = ["id", "name", "my_country", "my_country__name", "my_country__my_user__name"]

    def get_my_country__name(self, obj):
        return obj.my_country.name if obj.my_country else None

    def get_my_country__my_user__name(self, obj):
        return obj.my_country.my_user.username if obj.my_country and obj.my_country.my_user else None

    def create(self, validated_data):
        validated_data["my_user"] = self.context["request"].user
        return super().create(validated_data)


class CitySerializer(serializers.ModelSerializer):
    """
    Serializer for City model
    - Includes state name as SerializerMethodField
    - Validates population constraint
    """
    my_state__name = serializers.SerializerMethodField()

    class Meta:
        model = City
        fields = [
            "id", "name", "city_code", "population",
            "num_of_adult_males", "num_of_adult_females",
            "my_state", "my_state__name"
        ]

    def get_my_state__name(self, obj):
        return obj.my_state.name if obj.my_state else None

    def validate(self, data):
        if data["population"] <= (data.get("num_of_adult_males", 0) + data.get("num_of_adult_females", 0)):
            raise serializers.ValidationError(
                "Population must be greater than the sum of adult males and females."
            )
        return data

    def create(self, validated_data):
        validated_data["my_user"] = self.context["request"].user
        return super().create(validated_data)
