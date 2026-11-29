from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from objetos import views
urlpatterns=[path('admin/',admin.site.urls),path('entrar/',auth_views.LoginView.as_view(),name='login'),path('sair/',auth_views.LogoutView.as_view(),name='logout'),path('cadastro/',views.signup,name='signup'),path('',include('objetos.urls'))]
