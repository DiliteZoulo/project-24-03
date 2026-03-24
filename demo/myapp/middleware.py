import time
import logging
from .models import RequestTracker

logger = logging.getLogger(__name__)

class RequestTrackerMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        start_time = time.time()
        
        response = self.get_response(request)
        
        # Calculer le temps de réponse
        response_time = (time.time() - start_time) * 1000  # en millisecondes
        
        # Enregistrer la requête
        try:
            RequestTracker.objects.create(
                request_type=request.method,
                endpoint=request.path,
                status_code=response.status_code,
                response_time=response_time,
                data_size=len(response.content) if hasattr(response, 'content') else None,
                user=request.user.username if request.user.is_authenticated else 'anonymous',
            )
        except Exception as e:
            logger.error(f"Error tracking request: {e}")
        
        return response