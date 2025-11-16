"""Task definitions for the Egyptian Produce AI System."""

from .search_task import create_search_task
from .scraper_task import create_scraper_task
from .structurer_task import create_structurer_task
from .predictor_task import create_predictor_task
from .history_task import create_history_task

__all__ = [
    "create_search_task",
    "create_scraper_task",
    "create_structurer_task", 
    "create_predictor_task",
    "create_history_task"
]