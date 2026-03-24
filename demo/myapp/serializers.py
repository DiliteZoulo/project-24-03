from rest_framework import serializers
from .models import RequestTracker

class RequestTrackerSerializer(serializers.ModelSerializer):
    class Meta:
        model = RequestTracker
        fields = '__all__'