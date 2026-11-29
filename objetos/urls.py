from django.urls import path
from . import views
urlpatterns=[path('',views.home,name='home'),path('painel/',views.dashboard,name='dashboard'),path('objetos/',views.lista,name='lista'),path('objetos/novo/',views.criar,name='criar'),path('objetos/<int:pk>/',views.detalhe,name='detalhe'),path('objetos/<int:pk>/editar/',views.editar,name='editar'),path('objetos/<int:pk>/excluir/',views.excluir,name='excluir'),path('objetos/<int:pk>/devolver/',views.devolver,name='devolver'),path('objetos/<int:pk>/foto/',views.foto,name='foto')]
