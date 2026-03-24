from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from .models import RequestTracker
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Count, Avg
from django.utils import timezone
from datetime import timedelta
from .serializers import RequestTrackerSerializer

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})

@login_required
def home(request):
    return render(request, 'home.html')

@login_required
def dashboard(request):
    """Dashboard pour tracker les requêtes"""
    last_24h = timezone.now() - timedelta(hours=24)
    
    # Statistiques globales
    total_requests = RequestTracker.objects.count()
    requests_24h = RequestTracker.objects.filter(timestamp__gte=last_24h).count()
    
    # Temps de réponse moyen
    avg_response_time = RequestTracker.objects.aggregate(Avg('response_time'))['response_time__avg'] or 0
    
    # Erreurs (status >= 400)
    errors_count = RequestTracker.objects.filter(status_code__gte=400).count()
    
    # Top endpoints
    top_endpoints = RequestTracker.objects.values('endpoint').annotate(
        count=Count('id'),
        avg_response=Avg('response_time')
    ).order_by('-count')[:10]
    
    # Requêtes par type
    requests_by_type = RequestTracker.objects.values('request_type').annotate(count=Count('id'))
    
    # Requêtes avec erreurs récentes
    recent_errors = RequestTracker.objects.filter(
        error_message__isnull=False
    ).order_by('-timestamp')[:5]
    
    # Modèles IA les plus utilisés
    ai_models = RequestTracker.objects.filter(
        ai_model_name__isnull=False
    ).values('ai_model_name').annotate(count=Count('id')).order_by('-count')
    
    # Dernières requêtes
    recent_requests = RequestTracker.objects.order_by('-timestamp')[:20]
    
    context = {
        'total_requests': total_requests,
        'requests_24h': requests_24h,
        'avg_response_time': f"{avg_response_time:.2f}",
        'errors_count': errors_count,
        'top_endpoints': top_endpoints,
        'requests_by_type': requests_by_type,
        'recent_errors': recent_errors,
        'ai_models': ai_models,
        'recent_requests': recent_requests,
    }
    
    return render(request, 'dashboard.html', context)
class RequestTrackerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RequestTracker.objects.all()
    serializer_class = RequestTrackerSerializer
    ordering = ['-timestamp']

@api_view(['GET'])
def dashboard_stats(request):
    """Statistiques du dashboard"""
    last_24h = timezone.now() - timedelta(hours=24)
    
    total_requests = RequestTracker.objects.count()
    requests_24h = RequestTracker.objects.filter(timestamp__gte=last_24h).count()
    avg_response_time = RequestTracker.objects.aggregate(Avg('response_time'))['response_time__avg'] or 0
    errors_count = RequestTracker.objects.filter(status_code__gte=400).count()
    
    top_endpoints = list(RequestTracker.objects.values('endpoint').annotate(
        count=Count('id'),
        avg_response=Avg('response_time')
    ).order_by('-count')[:10])
    
    requests_by_type = list(RequestTracker.objects.values('request_type').annotate(count=Count('id')))
    
    ai_models = list(RequestTracker.objects.filter(
        ai_model_name__isnull=False
    ).values('ai_model_name').annotate(count=Count('id')).order_by('-count'))
    
    return Response({
        'total_requests': total_requests,
        'requests_24h': requests_24h,
        'avg_response_time': f"{avg_response_time:.2f}",
        'errors_count': errors_count,
        'top_endpoints': top_endpoints,
        'requests_by_type': requests_by_type,
        'ai_models': ai_models,
    })