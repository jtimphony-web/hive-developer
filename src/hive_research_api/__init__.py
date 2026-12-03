"""HIVE Research API client. No automatic research execution or spending."""
from .client import HiveResearchClient, ClientError

__version__ = "0.1.0"
__all__ = ["HiveResearchClient", "ClientError"]
