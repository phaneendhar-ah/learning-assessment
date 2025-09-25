"""
URL configuration for user_exercise project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import include, path
from django.contrib import admin
from django.urls import path

from user_exercise import views

urlpatterns = [
    path('admin/', admin.site.urls),
]

from django.urls import path
from .views import (
    CountryListCreateView,
    CountryRetrieveUpdateDestroyView,
    RefreshTokenView,
    SignUpView,
    UserListCreateView, 
    UserRetrieveUpdateDestroyView,
    SignInView, SignOutView, CityListCreateView, CityRetrieveUpdateDestroyView , StateListCreateView, StateRetrieveUpdateDestroyView
)

urlpatterns = [
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<uuid:pk>/", UserRetrieveUpdateDestroyView.as_view(), name="user-detail"),

    path("auth/signin/", SignInView.as_view(), name="sign-in"),
    path("auth/signout/", SignOutView.as_view(), name="sign-out"),
    path("auth/signup/", SignUpView.as_view(), name="sign-up"),
    path("auth/refresh/", RefreshTokenView.as_view(), name="token-refresh"),

    path("countries/", CountryListCreateView.as_view(), name="country-list-create"),
    path("countries/<uuid:pk>/", CountryRetrieveUpdateDestroyView.as_view(), name="country-detail"),


    path("states/", StateListCreateView.as_view(), name="state-list-create"),
    path("states/<uuid:pk>/", StateRetrieveUpdateDestroyView.as_view(), name="state-detail"),


    path("cities/", CityListCreateView.as_view(), name="city-list-create"),
    path("cities/<uuid:pk>/", CityRetrieveUpdateDestroyView.as_view(), name="city-detail"),

    path("silk/", include("silk.urls")),
]
