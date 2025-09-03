"""
Custom exceptions for pypushover
"""


class PushoverError(Exception):
    """Base exception for all Pushover-related errors"""
    pass


class ConfigError(PushoverError):
    """Raised when there's an issue with configuration"""
    pass


class APIError(PushoverError):
    """Raised when the Pushover API returns an error"""
    def __init__(self, message, errors=None, status_code=None):
        super().__init__(message)
        self.errors = errors or []
        self.status_code = status_code
