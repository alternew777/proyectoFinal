from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from .models import ChampionshipConfig, Team, Player, RegistrationCode
from .forms import TeamRegistrationForm, PlayerForm


def home(request):
    # Obtener o crear configuración del campeonato
    config = ChampionshipConfig.objects.first()
    if not config:
        config = ChampionshipConfig.objects.create()
    
    # Contar equipos registrados
    registered_teams = Team.objects.count()
    
    context = {
        'registration_open': config.registration_open,
        'registered_teams': registered_teams,
        'max_teams': config.max_teams,
        'max_players': config.max_players_per_team,
    }
    
    return render(request, 'core/home.html', context)

def team_registration(request):
    # Obtener configuración
    config = ChampionshipConfig.objects.first()
    if not config:
        config = ChampionshipConfig.objects.create()
    
    # Verificar si el registro está abierto
    if not config.registration_open:
        messages.error(request, "El registro está cerrado actualmente.")
        return redirect('home')
    
    # Verificar si hay cupos disponibles
    if Team.objects.count() >= config.max_teams:
        messages.error(request, f"Se ha alcanzado el límite máximo de {config.max_teams} equipos.")
        return redirect('home')
    
    if request.method == 'POST':
        form = TeamRegistrationForm(request.POST)
        if form.is_valid():
            # Obtener el código de registro validado
            registration_code = form.cleaned_data['registration_code']
            
            # Crear el equipo pero no guardar todavía
            team = form.save(commit=False)
            team.registration_code = registration_code
            team.save()
            
            # Marcar el código como usado
            registration_code.is_used = True
            registration_code.save()
            
            # ¡CREAR AUTOMÁTICAMENTE AL CAPITÁN COMO PRIMER JUGADOR!
            captain_player = Player(
                team=team,
                full_name=team.captain_name,
                dni=f"CAP-{team.id}",  # DNI temporal único
                phone=team.captain_phone,
                email=team.captain_email,
                is_captain=True
            )
            captain_player.save()
            
            messages.success(request, f"¡Equipo '{team.name}' registrado exitosamente! El capitán ha sido agregado automáticamente. Ahora puedes agregar los demás jugadores.")
            return redirect('add_players', team_id=team.id)
    else:
        form = TeamRegistrationForm()
    
    context = {
        'form': form,
        'config': config,
        'registered_teams': Team.objects.count(),
    }
    
    return render(request, 'core/team_registration.html', context)

def add_players(request, team_id):
    team = get_object_or_404(Team, id=team_id)
    config = ChampionshipConfig.objects.first()
    
    # Verificar si el equipo está bloqueado
    if team.is_locked:
        messages.error(request, "Este equipo ya está completo y bloqueado. Contacta al administrador para modificaciones.")
        return redirect('team_detail', team_id=team.id)
    
    # Contar jugadores actuales
    current_players = team.players.count()
    players_remaining = config.max_players_per_team - current_players
    
    if request.method == 'POST':
        form = PlayerForm(request.POST)
        if form.is_valid():
            # Verificar que no se exceda el límite
            if current_players >= config.max_players_per_team:
                messages.error(request, f"Ya has alcanzado el límite de {config.max_players_per_team} jugadores.")
                return redirect('add_players', team_id=team.id)
            
            try:
                # CREAR JUGADOR MANUALMENTE - SIN USAR form.save()
                player = Player(
                    team=team,
                    full_name=form.cleaned_data['full_name'],
                    dni=form.cleaned_data['dni'],
                    phone=form.cleaned_data['phone'],
                    email=form.cleaned_data['email'],
                    is_captain=False  # ← ¡CAMBIADO! Ya no hacer capitán a nuevos jugadores
                )
                player.full_clean()  # Validación manual si es necesario
                player.save()
                
                messages.success(request, f"Jugador {player.full_name} agregado exitosamente!")
                
                # Verificar si el equipo está completo y bloquearlo
                team.check_and_lock()
                
                if team.is_locked:
                    messages.info(request, "¡Equipo completo! El registro ha sido bloqueado automáticamente.")
                    return redirect('team_detail', team_id=team.id)
                else:
                    return redirect('add_players', team_id=team.id)
                    
            except Exception as e:
                messages.error(request, f"Error al guardar jugador: {str(e)}")
    else:
        form = PlayerForm()
    
    context = {
        'team': team,
        'form': form,
        'current_players': current_players,
        'players_remaining': players_remaining,
        'max_players': config.max_players_per_team,
        'is_complete': team.is_locked,
    }
    
    return render(request, 'core/add_players.html', context)

def team_detail(request, team_id):
    team = get_object_or_404(Team, id=team_id)
    players = team.players.all()
    config = ChampionshipConfig.objects.first()
    
    context = {
        'team': team,
        'players': players,
        'max_players': config.max_players_per_team,
    }
    
    return render(request, 'core/team_detail.html', context)


def is_admin(user):
    return user.is_staff

@user_passes_test(is_admin)
def admin_dashboard(request):
    config = ChampionshipConfig.objects.first()
    teams = Team.objects.all().order_by('-created_at')
    total_teams = teams.count()
    complete_teams = teams.filter(is_locked=True).count()
    incomplete_teams = teams.filter(is_locked=False).count()
    
    # Códigos
    total_codes = RegistrationCode.objects.count()
    used_codes = RegistrationCode.objects.filter(is_used=True).count()
    available_codes = RegistrationCode.objects.filter(is_used=False, is_active=True).count()
    
    context = {
        'config': config,
        'teams': teams,
        'total_teams': total_teams,
        'complete_teams': complete_teams,
        'incomplete_teams': incomplete_teams,
        'total_codes': total_codes,
        'used_codes': used_codes,
        'available_codes': available_codes,
    }
    return render(request, 'core/admin_dashboard.html', context)

@user_passes_test(is_admin)
def admin_team_management(request, team_id):
    team = get_object_or_404(Team, id=team_id)
    
    if request.method == 'POST':
        # Permitir desbloquear equipo para continuar registro
        if 'unlock_team' in request.POST:
            team.is_locked = False
            team.save()
            messages.success(request, f"Equipo {team.name} desbloqueado. Puede continuar con el registro.")
            return redirect('admin_team_management', team_id=team.id)
        
        # Permitir eliminar equipo
        elif 'delete_team' in request.POST:
            team_name = team.name
            registration_code = team.registration_code
            code_number = registration_code.code
    
        # Primero guardar referencia al código, luego eliminar equipo
        team.delete()
        # Ahora eliminar manualmente el código
        registration_code.delete()
    
        messages.success(request, f"✅ Equipo '{team_name}' eliminado exitosamente. Código {code_number} eliminado permanentemente.")
        return redirect('admin_dashboard')
    
    
    players = team.players.all()
    config = ChampionshipConfig.objects.first()
    
    context = {
        'team': team,
        'players': players,
        'max_players': config.max_players_per_team,
    }
    return render(request, 'core/admin_team_management.html', context)

@user_passes_test(is_admin)
def generate_codes(request):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 10))
        
        import uuid
        for _ in range(quantity):
            code = str(uuid.uuid4())[:8].upper()
            RegistrationCode.objects.create(code=code)
        
        messages.success(request, f"✅ {quantity} códigos generados exitosamente!")
        return redirect('admin_dashboard')
    
    # Pasar estadísticas al template
    total_codes = RegistrationCode.objects.count()
    used_codes = RegistrationCode.objects.filter(is_used=True).count()
    available_codes = RegistrationCode.objects.filter(is_used=False, is_active=True).count()
    
    context = {
        'total_codes': total_codes,
        'used_codes': used_codes,
        'available_codes': available_codes,
    }
    
    return render(request, 'core/admin_generate_codes.html', context)



def tabla_posiciones(request):
    return render(request, 'core/tabla_posiciones.html')

def partidos(request):
    return render(request, 'core/partidos.html')

def grupos(request):
    return render(request, 'core/grupos.html')

def informacion(request):
    return render(request, 'core/informacion.html')