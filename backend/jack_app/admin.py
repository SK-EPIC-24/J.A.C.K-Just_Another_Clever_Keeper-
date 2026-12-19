from django.contrib import admin
from .models import AccessLog, CacheLog, DecisionLog, Experiment, FileMetadata, ProcessingLog

for model in (FileMetadata, AccessLog, CacheLog, DecisionLog, Experiment, ProcessingLog):
    admin.site.register(model)
