"""Import shared config and src modules onto sys.path."""
from __future__ import annotations

import importlib
import sys

from backend.paths import PROJECT_ROOT, SRC_DIR

for path in (str(PROJECT_ROOT), str(SRC_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

_config = importlib.import_module("01_xIoTz_AI_Config")
AI_ENGINES = _config.AI_ENGINES
LOCAL_MODEL_MAP = _config.LOCAL_MODEL_MAP
CLOUD_MODEL_MAP = _config.CLOUD_MODEL_MAP
OLLAMA_CLOUD_HOST = _config.OLLAMA_CLOUD_HOST
GENIE_MODEL = _config.GENIE_MODEL
BASE_URL = _config.BASE_URL
URL_MAP = _config.URL_MAP
QUERY_MAP = _config.QUERY_MAP
CUSTOMERS = _config.CUSTOMERS

BrandManager = importlib.import_module("04_xIoTz_Brand_Manager").BrandManager
_summarizer = importlib.import_module("03_xIoTz_AI_Summarizer")
get_entity_resolution_service = _summarizer.get_entity_resolution_service
EntityResolutionService = _summarizer.EntityResolutionService
