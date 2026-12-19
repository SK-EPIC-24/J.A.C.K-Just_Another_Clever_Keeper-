from django.db import models

class FileMetadata(models.Model):
    LOCATION_CHOICES = [("LOCAL", "Local"), ("CLOUD", "Cloud"), ("CACHE", "Cache")]
    PROCESSING_CHOICES = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High")]
    SENSITIVITY_CHOICES = [("LOW", "Low"), ("NORMAL", "Normal"), ("HIGH", "High")]
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=100)
    file_size = models.BigIntegerField(default=0)
    storage_location = models.CharField(max_length=10, choices=LOCATION_CHOICES, default="LOCAL")
    access_frequency = models.FloatField(default=0)
    processing_requirement = models.CharField(max_length=10, choices=PROCESSING_CHOICES, default="LOW")
    sensitivity = models.CharField(max_length=10, choices=SENSITIVITY_CHOICES, default="NORMAL")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_accessed = models.DateTimeField(null=True, blank=True)
    access_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.file_name

class AccessLog(models.Model):
    file = models.ForeignKey(FileMetadata, on_delete=models.CASCADE, related_name="access_logs")
    access_time = models.DateTimeField(auto_now_add=True)
    source_location = models.CharField(max_length=20)
    cache_hit = models.BooleanField(default=False)
    latency = models.FloatField(default=0)
    data_transferred = models.BigIntegerField(default=0)

class CacheLog(models.Model):
    file = models.ForeignKey(FileMetadata, on_delete=models.CASCADE, related_name="cache_logs")
    event_type = models.CharField(max_length=10)
    timestamp = models.DateTimeField(auto_now_add=True)
    reason = models.CharField(max_length=255, blank=True)

class ProcessingLog(models.Model):
    file = models.ForeignKey(FileMetadata, on_delete=models.CASCADE, related_name="processing_logs")
    processing_location = models.CharField(max_length=20)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    processing_time = models.FloatField(default=0)
    cpu_usage = models.FloatField(default=0)
    memory_usage = models.FloatField(default=0)
    status = models.CharField(max_length=20, default="SUCCESS")
    result = models.JSONField(default=dict, blank=True)

class DecisionLog(models.Model):
    file = models.ForeignKey(FileMetadata, on_delete=models.CASCADE, related_name="decision_logs", null=True, blank=True)
    decision = models.CharField(max_length=30)
    reason = models.TextField()
    decision_score = models.FloatField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)
    input_snapshot = models.JSONField(default=dict)

class Experiment(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="DRAFT")
    dataset = models.JSONField(default=dict, blank=True)
    results = models.JSONField(default=dict, blank=True)
