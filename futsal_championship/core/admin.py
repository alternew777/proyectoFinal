from django.contrib import admin
from .models import ChampionshipConfig, RegistrationCode, Team, Player

@admin.register(ChampionshipConfig)
class ChampionshipConfigAdmin(admin.ModelAdmin):
    list_display = ['name', 'max_teams', 'max_players_per_team', 'registration_open']
    
    def has_add_permission(self, request):
        # Permitir solo una configuración
        return not ChampionshipConfig.objects.exists()

@admin.register(RegistrationCode)
class RegistrationCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'is_used', 'is_active', 'created_at']
    list_filter = ['is_used', 'is_active']
    actions = ['generate_codes']

    def generate_codes(modeladmin, request, queryset):
        # Acción para generar códigos desde el admin
        from .models import RegistrationCode
        import uuid
        
        for _ in range(10):  # Generar 10 códigos
            RegistrationCode.objects.create(code=str(uuid.uuid4())[:8].upper())
        
        modeladmin.message_user(request, "10 códigos generados exitosamente")
    
    generate_codes.short_description = "Generar 10 códigos nuevos"

class PlayerInline(admin.TabularInline):
    model = Player
    extra = 1
    max_num = 12

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'captain_name', 'university', 'career', 'is_locked', 'created_at']
    list_filter = ['category', 'university', 'career', 'is_locked']
    inlines = [PlayerInline]

@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'dni', 'team', 'is_captain']
    list_filter = ['team', 'is_captain']