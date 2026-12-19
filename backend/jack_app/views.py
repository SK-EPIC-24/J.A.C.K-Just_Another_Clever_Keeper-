import mimetypes
import time
from pathlib import Path
import psutil
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from .engine import decide
from .models import FileMetadata, AccessLog, CacheLog, ProcessingLog, DecisionLog, Experiment
from .processing import timed_process
from .serializers import FileSerializer, DecisionSerializer, ExperimentSerializer
from .storage import copy_file, delete_file, path_for, save_upload

class FileViewSet(viewsets.ModelViewSet):
    queryset = FileMetadata.objects.all().order_by("-created_at")
    serializer_class = FileSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    @action(detail=False, methods=["post"], url_path="upload")
    def upload(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"error": "A file is required."}, status=status.HTTP_400_BAD_REQUEST)
        allowed = {".txt", ".csv", ".json", ".pdf", ".jpg", ".jpeg", ".png", ".md"}
        suffix = Path(upload.name).suffix.lower()
        if suffix not in allowed:
            return Response({"error": "Unsupported format. Use TXT, CSV, JSON, PDF, JPG or PNG."}, status=400)
        if upload.size > 100 * 1024 * 1024:
            return Response({"error": "File exceeds the 100 MB local prototype limit."}, status=400)
        inputs = {
            "file_size": upload.size,
            "access_frequency": float(request.data.get("access_frequency", 0)),
            "processing_requirement": request.data.get("processing_requirement", "LOW"),
            "local_storage_available": True,
            "network_latency": float(request.data.get("network_latency", 80)),
            "bandwidth": float(request.data.get("bandwidth", 100)),
            "sensitivity": request.data.get("sensitivity", "NORMAL"),
            "cpu_available": float(request.data.get("cpu_available", 50)),
            "memory_available": float(request.data.get("memory_available", 50)),
        }
        result = decide(inputs)
        location = "CLOUD" if result["decision"] == "CLOUD" else "LOCAL"
        save_upload(upload, location.lower() + "_storage")
        record = FileMetadata.objects.create(file_name=Path(upload.name).name, file_type=mimetypes.guess_type(upload.name)[0] or "application/octet-stream", file_size=upload.size, storage_location=location, access_frequency=inputs["access_frequency"], processing_requirement=inputs["processing_requirement"], sensitivity=inputs["sensitivity"])
        DecisionLog.objects.create(file=record, decision=result["decision"], reason=result["reason"], decision_score=result["decision_score"], input_snapshot=inputs)
        return Response({"file": FileSerializer(record).data, "decision": result}, status=201)

    @action(detail=True, methods=["post"])
    def access(self, request, pk=None):
        record = self.get_object()
        start = time.perf_counter()
        source = record.storage_location
        cache_hit = False
        if record.storage_location == "CLOUD":
            cached_path = path_for("cache", record.file_name)
            if cached_path.exists():
                source = "CACHE"
                cache_hit = True
                CacheLog.objects.create(file=record, event_type="HIT", reason="Cached cloud file requested")
            else:
                CacheLog.objects.create(file=record, event_type="MISS", reason="Cloud file not in local cache")
                copy_file(record.file_name, "cloud_storage", "cache")
                CacheLog.objects.create(file=record, event_type="INSERT", reason="Cloud access populated local cache")
                source = "CLOUD"
        if source == "CLOUD":
            time.sleep(0.08)
        latency = round((time.perf_counter() - start) * 1000, 3)
        record.access_count += 1
        record.access_frequency = min(100, record.access_frequency + 1)
        record.last_accessed = timezone.now()
        record.save(update_fields=["access_count", "access_frequency", "last_accessed", "updated_at"])
        AccessLog.objects.create(file=record, source_location=source, cache_hit=cache_hit, latency=latency, data_transferred=0 if cache_hit else record.file_size)
        return Response({"source": source, "cache_hit": cache_hit, "latency": latency, "data_transferred": 0 if cache_hit else record.file_size})

    @action(detail=True, methods=["post"])
    def analyze(self, request, pk=None):
        record = self.get_object()
        result = decide({"file_size": record.file_size, "access_frequency": record.access_frequency, "processing_requirement": record.processing_requirement, "local_storage_available": True, "network_latency": 80, "bandwidth": 100, "sensitivity": record.sensitivity})
        DecisionLog.objects.create(file=record, decision=result["decision"], reason=result["reason"], decision_score=result["decision_score"], input_snapshot={"file_size": record.file_size, "access_frequency": record.access_frequency})
        return Response(result)

    @action(detail=True, methods=["post"])
    def process(self, request, pk=None):
        record = self.get_object()
        path = next((path_for(location, record.file_name) for location in ("local_storage", "cloud_storage", "cache") if path_for(location, record.file_name).exists()), None)
        if not path:
            return Response({"error": "Physical file not found."}, status=404)
        started = timezone.now()
        try:
            result, elapsed = timed_process(path, record.file_type)
            ProcessingLog.objects.create(file=record, processing_location="CLOUD_SIMULATED" if request.data.get("location") == "CLOUD" else "LOCAL", start_time=started, end_time=timezone.now(), processing_time=elapsed, cpu_usage=psutil.cpu_percent(), memory_usage=psutil.virtual_memory().percent, result=result)
            return Response({"result": result, "processing_time": elapsed})
        except Exception as exc:
            ProcessingLog.objects.create(file=record, processing_location="LOCAL", start_time=started, end_time=timezone.now(), processing_time=0, cpu_usage=psutil.cpu_percent(), memory_usage=psutil.virtual_memory().percent, status="FAILED", result={"error": str(exc)})
            return Response({"error": "Processing failed for this file."}, status=422)

    def destroy(self, request, *args, **kwargs):
        record = self.get_object()
        delete_file(record.file_name)
        return super().destroy(request, *args, **kwargs)

@api_view(["post"])
def decisions(request):
    result = decide(request.data)
    DecisionLog.objects.create(decision=result["decision"], reason=result["reason"], decision_score=result["decision_score"], input_snapshot=request.data)
    return Response(result)

@api_view(["get"])
def metrics(request):
    files = FileMetadata.objects.all()
    accesses = AccessLog.objects.all()
    hits = accesses.filter(cache_hit=True).count()
    misses = accesses.filter(cache_hit=False).count()
    total = hits + misses
    return Response({"total_files": files.count(), "local_files": files.filter(storage_location="LOCAL").count(), "cloud_files": files.filter(storage_location="CLOUD").count(), "cached_files": files.filter(storage_location="CACHE").count(), "cache_hits": hits, "cache_misses": misses, "cache_hit_rate": round(hits / total * 100, 2) if total else 0, "average_latency": round(sum(access.latency for access in accesses) / accesses.count(), 2) if accesses.exists() else 0, "data_transferred": sum(access.data_transferred for access in accesses), "recent_accesses": [{"time": access.access_time.strftime("%H:%M"), "latency": access.latency, "source": access.source_location} for access in accesses.order_by("-access_time")[:12]]})

@api_view(["get"])
def monitoring(request):
    return Response({"cpu": psutil.cpu_percent(interval=0.1), "memory": psutil.virtual_memory().percent, "available_memory": psutil.virtual_memory().available, "disk": psutil.disk_usage(str(Path.cwd())).percent})

class ExperimentViewSet(viewsets.ModelViewSet):
    queryset = Experiment.objects.all().order_by("-created_at")
    serializer_class = ExperimentSerializer
