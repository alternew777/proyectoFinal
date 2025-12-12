from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.team_registration, name='team_registration'),
    path('team/<int:team_id>/players/', views.add_players, name='add_players'),
    path('team/<int:team_id>/', views.team_detail, name='team_detail'),
    
    # NUEVAS URLs para las pestañas
    path('tabla-posiciones/', views.tabla_posiciones, name='tabla_posiciones'),
    path('partidos/', views.partidos, name='partidos'),
    path('grupos/', views.grupos, name='grupos'),
    path('informacion/', views.informacion, name='informacion'),
    
    # Nuevas URLs de administración (cambiamos 'admin/' por 'management/')
    path('management/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('management/team/<int:team_id>/', views.admin_team_management, name='admin_team_management'),
    path('management/generate-codes/', views.generate_codes, name='generate_codes'),
]