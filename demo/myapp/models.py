from django.db import models
from django.utils import timezone

class RequestTracker(models.Model):
    REQUEST_TYPES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('DELETE', 'DELETE'),
    ]
    
    STATUS_CHOICES = [
        (200, '200 OK'),
        (201, '201 Created'),
        (400, '400 Bad Request'),
        (401, '401 Unauthorized'),
        (404, '404 Not Found'),
        (500, '500 Server Error'),
    ]
    
    # Informations de la requête
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    request_type = models.CharField(max_length=10, choices=REQUEST_TYPES)
    endpoint = models.CharField(max_length=255)
    
    # Réponse
    status_code = models.IntegerField(choices=STATUS_CHOICES)
    response_time = models.FloatField(help_text="Response time in milliseconds")
    data_size = models.IntegerField(help_text="Size of response in bytes", null=True, blank=True)
    
    # Erreurs et modèle IA
    error_message = models.TextField(blank=True, null=True)
    ai_model_name = models.CharField(max_length=100, blank=True, null=True)
    
    # Métadonnées additionnelles
    user = models.CharField(max_length=100, blank=True, null=True)
    database_queries = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['endpoint', '-timestamp']),
            models.Index(fields=['status_code', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.request_type} {self.endpoint} - {self.status_code} ({self.response_time}ms)"