"""
pypushover - A simple Python package for sending Pushover notifications

This package provides a straightforward way to send notifications using the Pushover service.
It reads configuration from ~/.pushover and provides simple methods for sending notifications.
"""

from .client import PushoverClient, create_config_file
from .exceptions import PushoverError, ConfigError, APIError

__version__ = "0.1"
__author__ = "Matthew G. Son"
__email__ = "gsist156@gmail.com"

__all__ = ["PushoverClient", "create_config_file", "PushoverError", "ConfigError", "APIError"]
