from django.test import TestCase
from .engine import decide

class DecisionEngineTests(TestCase):
    def test_small_frequent_is_local(self):
        result = decide({"file_size": 1000, "access_frequency": 90, "local_storage_available": True})
        self.assertEqual(result["decision"], "LOCAL")

    def test_large_rare_is_cloud(self):
        result = decide({"file_size": 100 * 1024 * 1024, "access_frequency": 5, "local_storage_available": False})
        self.assertEqual(result["decision"], "CLOUD")

    def test_repeated_cloud_is_cache(self):
        result = decide({"current_location": "CLOUD", "access_frequency": 5})
        self.assertEqual(result["decision"], "CACHE")

    def test_high_processing_with_limited_resources_is_cloud(self):
        result = decide({"processing_requirement": "HIGH", "cpu_available": 20, "memory_available": 20, "bandwidth": 100})
        self.assertEqual(result["decision"], "CLOUD_PROCESSING")
