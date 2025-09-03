import os
import json
import configparser
from pathlib import Path
import requests
from typing import Optional, Dict, Any, List, Union

from .exceptions import ConfigError, APIError


class PushoverClient:
    """
    A simple client for sending Pushover notifications
    
    Reads configuration from ~/.pushover file which should contain:
    [DEFAULT]
    user = your_user_key_here
    token = your_app_token_here
    
    Alternatively, you can provide user and token directly:
    client = PushoverClient(user="your_user_key", token="your_app_token")
    """
    
    API_URL = "https://api.pushover.net/1/messages.json"
    
    def __init__(self, config_file: Optional[str] = None, user: Optional[str] = None, token: Optional[str] = None):
        """
        Initialize the Pushover client
        
        Args:
            config_file: Path to config file. Defaults to ~/.pushover
            user: Pushover user key (overrides config file)
            token: Pushover app token (overrides config file)
        """
        if user and token:
            # Use provided credentials directly
            self.user = user
            self.token = token
        else:
            # Load from config file
            self.config_file = config_file or os.path.expanduser("~/.pushover")
            self.user, self.token = self._load_config()
    
    def _load_config(self) -> tuple[str, str]:
        """Load configuration from the config file"""
        if not os.path.exists(self.config_file):
            raise ConfigError(f"Config file not found: {self.config_file}. Either create the file or provide user/token directly to PushoverClient(user='...', token='...')")
        
        config = configparser.ConfigParser()
        try:
            config.read(self.config_file)
            user = config.get('DEFAULT', 'user', fallback=None)
            token = config.get('DEFAULT', 'token', fallback=None)
            
            if not user:
                raise ConfigError("Missing 'user' key in config file")
            if not token:
                raise ConfigError("Missing 'token' key in config file")
                
            return user, token
            
        except Exception as e:
            raise ConfigError(f"Error reading config file: {e}")
    
    def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        priority: int = 0,
        sound: Optional[str] = None,
        device: Optional[str] = None,
        url: Optional[str] = None,
        url_title: Optional[str] = None,
        html: bool = False,
        monospace: bool = False,
        timestamp: Optional[int] = None,
        ttl: Optional[int] = None,
        retry: Optional[int] = None,
        expire: Optional[int] = None,
        callback: Optional[str] = None,
        tags: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send a message via Pushover
        
        Args:
            message: The message content (required, max 1024 characters)
            title: Message title (optional, max 250 characters)
            priority: Message priority (-2, -1, 0, 1, 2). Default: 0
            sound: Sound name (optional)
            device: Target device name (optional)
            url: Supplementary URL (optional, max 512 characters)
            url_title: URL title (optional, max 100 characters)
            html: Enable HTML formatting (optional)
            monospace: Enable monospace formatting (optional)
            timestamp: Unix timestamp for message time (optional)
            ttl: Time to live in seconds (optional)
            retry: Retry interval for emergency priority (required if priority=2)
            expire: Expiration time for emergency priority (required if priority=2)
            callback: Callback URL for emergency priority (optional)
            tags: Comma-separated tags for emergency priority (optional)
        
        Returns:
            API response as dictionary
            
        Raises:
            APIError: If the API request fails
        """
        # Validate message length
        if len(message) > 1024:
            raise APIError("Message too long (max 1024 characters)")
        
        if title and len(title) > 250:
            raise APIError("Title too long (max 250 characters)")
        
        if url and len(url) > 512:
            raise APIError("URL too long (max 512 characters)")
        
        if url_title and len(url_title) > 100:
            raise APIError("URL title too long (max 100 characters)")
        
        # Validate priority
        if priority not in [-2, -1, 0, 1, 2]:
            raise APIError("Priority must be -2, -1, 0, 1, or 2")
        
        # Emergency priority validation
        if priority == 2:
            if retry is None or expire is None:
                raise APIError("Emergency priority requires both 'retry' and 'expire' parameters")
            if retry < 30:
                raise APIError("Retry interval must be at least 30 seconds")
            if expire > 10800:
                raise APIError("Expire time must be at most 10800 seconds (3 hours)")
        
        # Build request data
        data = {
            "token": self.token,
            "user": self.user,
            "message": message
        }
        
        # Add optional parameters
        if title:
            data["title"] = title
        if priority != 0:
            data["priority"] = priority
        if sound:
            data["sound"] = sound
        if device:
            data["device"] = device
        if url:
            data["url"] = url
        if url_title:
            data["url_title"] = url_title
        if html:
            data["html"] = 1
        if monospace:
            data["monospace"] = 1
        if timestamp:
            data["timestamp"] = timestamp
        if ttl:
            data["ttl"] = ttl
        if retry:
            data["retry"] = retry
        if expire:
            data["expire"] = expire
        if callback:
            data["callback"] = callback
        if tags:
            data["tags"] = tags
        
        # Send request
        try:
            response = requests.post(self.API_URL, data=data, timeout=30)
            result = response.json()
            
            if response.status_code == 200 and result.get("status") == 1:
                return result
            else:
                error_msg = "API request failed"
                errors = result.get("errors", [])
                if errors:
                    error_msg = f"API errors: {', '.join(errors)}"
                raise APIError(error_msg, errors, response.status_code)
                
        except requests.RequestException as e:
            raise APIError(f"Network error: {e}")
        except ValueError as e:
            raise APIError(f"Invalid JSON response: {e}")
    
    def send_notification(self, message: str, **kwargs) -> Dict[str, Any]:
        """
        Convenience method that's an alias for send_message
        
        Args:
            message: The message content
            **kwargs: Additional arguments passed to send_message
            
        Returns:
            API response as dictionary
        """
        return self.send_message(message, **kwargs)
    
    def send_simple(self, message: str, title: Optional[str] = None) -> bool:
        """
        Send a simple message with minimal parameters
        
        Args:
            message: The message content
            title: Optional message title
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.send_message(message, title=title)
            return True
        except (APIError, ConfigError):
            return False
    
    def validate_user(self, device: Optional[str] = None) -> Dict[str, Any]:
        """
        Validate the user key and optionally a device
        
        Args:
            device: Optional device name to validate
            
        Returns:
            Validation response containing status and device info
            
        Raises:
            APIError: If validation fails
        """
        url = "https://api.pushover.net/1/users/validate.json"
        data = {
            "token": self.token,
            "user": self.user
        }
        
        if device:
            data["device"] = device
        
        try:
            response = requests.post(url, data=data, timeout=30)
            result = response.json()
            
            if response.status_code == 200:
                return result
            else:
                error_msg = "User validation failed"
                errors = result.get("errors", [])
                if errors:
                    error_msg = f"Validation errors: {', '.join(errors)}"
                raise APIError(error_msg, errors, response.status_code)
                
        except requests.RequestException as e:
            raise APIError(f"Network error during validation: {e}")
        except ValueError as e:
            raise APIError(f"Invalid JSON response during validation: {e}")
    
    def get_sounds(self) -> Dict[str, str]:
        """
        Get available notification sounds
        
        Returns:
            Dictionary of sound names and descriptions
            
        Raises:
            APIError: If the request fails
        """
        url = f"https://api.pushover.net/1/sounds.json?token={self.token}"
        
        try:
            response = requests.get(url, timeout=30)
            result = response.json()
            
            if response.status_code == 200 and result.get("status") == 1:
                return result.get("sounds", {})
            else:
                error_msg = "Failed to get sounds"
                errors = result.get("errors", [])
                if errors:
                    error_msg = f"API errors: {', '.join(errors)}"
                raise APIError(error_msg, errors, response.status_code)
                
        except requests.RequestException as e:
            raise APIError(f"Network error: {e}")
        except ValueError as e:
            raise APIError(f"Invalid JSON response: {e}")


def create_config_file(user_key: str, app_token: str, config_file: Optional[str] = None) -> None:
    """
    Create a configuration file with the provided user key and app token
    
    Args:
        user_key: Pushover user key
        app_token: Pushover application token
        config_file: Path to config file. Defaults to ~/.pushover
    """
    config_path = config_file or os.path.expanduser("~/.pushover")
    
    config = configparser.ConfigParser()
    config['DEFAULT'] = {
        'user': user_key,
        'token': app_token
    }
    
    with open(config_path, 'w') as f:
        config.write(f)
    
    # Set file permissions to be readable only by owner
    os.chmod(config_path, 0o600)
