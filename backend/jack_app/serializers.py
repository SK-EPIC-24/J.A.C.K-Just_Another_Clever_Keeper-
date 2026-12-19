from rest_framework import serializers
from .models import FileMetadata, DecisionLog, AccessLog, CacheLog, ProcessingLog, Experiment

class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileMetadata
        fields = "__all__"

class DecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = DecisionLog
        fields = "__all__"

class AccessSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessLog
        fields = "__all__"

class CacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = CacheLog
        fields = "__all__"

class ProcessingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessingLog
        fields = "__all__"

class ExperimentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Experiment
        fields = "__all__"
