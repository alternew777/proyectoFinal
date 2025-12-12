from django.db import models
import uuid
from django.core.exceptions import ValidationError

class ChampionshipConfig(models.Model):
    name = models.CharField(max_length=200, default="Campeonato de Futsal Ingeniería de Sistemas")
    max_teams = models.IntegerField(default=32)
    max_players_per_team = models.IntegerField(default=12)
    registration_open = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Permitir solo una configuración
        if not self.pk and ChampionshipConfig.objects.exists():
            return ChampionshipConfig.objects.first()
        return super().save(*args, **kwargs)

class RegistrationCode(models.Model):
    code = models.CharField(max_length=20, unique=True, default=uuid.uuid4)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        status = "Usado" if self.is_used else "Disponible"
        return f"{self.code} - {status}"

class Team(models.Model):
    CATEGORIES = [
        ('masculino', 'Masculino'),
        ('femenino', 'Femenino'),
        ('mixto', 'Mixto'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORIES, default='masculino')
    captain_name = models.CharField(max_length=100)
    captain_phone = models.CharField(max_length=15)
    captain_email = models.EmailField()
    university = models.CharField(max_length=100, default="Universidad Nacional de Ingeniería")
    career = models.CharField(max_length=100)
    registration_code = models.OneToOneField(RegistrationCode, on_delete=models.CASCADE)
    is_complete = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    def clean(self):
        # Validar que no se exceda el límite de equipos
        config = ChampionshipConfig.objects.first()
        if config and Team.objects.count() >= config.max_teams and not self.pk:
            raise ValidationError(f"Se ha alcanzado el límite máximo de {config.max_teams} equipos.")
        
    def check_and_lock(self):
        """Verifica si el equipo está completo y lo bloquea automáticamente"""
        config = ChampionshipConfig.objects.first()
        if self.players.count() >= config.max_players_per_team:
            self.is_locked = True
            self.is_complete = True
            self.save()

class Player(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='players')
    full_name = models.CharField(max_length=100)
    dni = models.CharField(max_length=20, unique=True)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    is_captain = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.full_name} - {self.team.name}"
    
    