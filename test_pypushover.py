#!/usr/bin/env python3
"""
Basic tests for py-pushover package
"""

import os
import tempfile
import unittest
from unittest.mock import patch, mock_open

# Import the package
try:
    from pypushover import PushoverClient, PushoverError, ConfigError, APIError, create_config_file
    print("✅ Successfully imported py-pushover package")
except ImportError as e:
    print(f"❌ Failed to import py-pushover: {e}")
    exit(1)


class TestPypushover(unittest.TestCase):
    """Basic tests for py-pushover functionality"""
    
    def test_import(self):
        """Test that all modules can be imported"""
        self.assertTrue(PushoverClient)
        self.assertTrue(PushoverError)
        self.assertTrue(ConfigError) 
        self.assertTrue(APIError)
        self.assertTrue(create_config_file)
    
    def test_config_file_creation(self):
        """Test config file creation"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            config_path = f.name
        
        try:
            create_config_file("test_user", "test_token", config_path)
            
            # Check file exists
            self.assertTrue(os.path.exists(config_path))
            
            # Check file contents
            with open(config_path, 'r') as f:
                content = f.read()
                self.assertIn('test_user', content)
                self.assertIn('test_token', content)
                
        finally:
            if os.path.exists(config_path):
                os.unlink(config_path)
    
    def test_direct_credentials(self):
        """Test initialization with direct credentials"""
        client = PushoverClient(user="test_user", token="test_token")
        self.assertEqual(client.user, "test_user")
        self.assertEqual(client.token, "test_token")
    
    def test_config_error_missing_file(self):
        """Test ConfigError when config file is missing"""
        with self.assertRaises(ConfigError):
            PushoverClient("/nonexistent/config/file")
    
    @patch('pypushover.client.os.path.exists')
    @patch('pypushover.client.configparser.ConfigParser.read')
    @patch('pypushover.client.configparser.ConfigParser.get')
    def test_config_error_missing_keys(self, mock_get, mock_read, mock_exists):
        """Test ConfigError when required keys are missing"""
        mock_exists.return_value = True
        mock_get.side_effect = [None, 'test_token']  # user=None, token='test_token'
        
        with self.assertRaises(ConfigError):
            PushoverClient()
    
    def test_message_validation(self):
        """Test message validation"""
        # Mock a valid config
        with patch('pypushover.client.os.path.exists', return_value=True), \
             patch('pypushover.client.configparser.ConfigParser.read'), \
             patch('pypushover.client.configparser.ConfigParser.get', side_effect=['test_user', 'test_token']):
            
            client = PushoverClient()
            
            # Test message too long
            with self.assertRaises(APIError):
                client.send_message("x" * 1025)  # Too long
            
            # Test invalid priority
            with self.assertRaises(APIError):
                client.send_message("test", priority=99)
            
            # Test emergency priority without required params
            with self.assertRaises(APIError):
                client.send_message("test", priority=2)  # Missing retry/expire


def run_basic_tests():
    """Run basic functionality tests"""
    print("🧪 Running basic tests...")
    
    # Test imports
    try:
        from pypushover import PushoverClient, PushoverError, ConfigError, APIError
        print("✅ All imports successful")
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test direct credentials
    try:
        client = PushoverClient(user="test_user", token="test_token")
        print("✅ Direct credentials initialization successful")
    except Exception as e:
        print(f"❌ Direct credentials error: {e}")
        return False
    
    # Test config file creation
    try:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            config_path = tmp.name
        
        create_config_file("test_user_key", "test_app_token", config_path)
        
        if os.path.exists(config_path):
            print("✅ Config file creation successful")
            os.unlink(config_path)
        else:
            print("❌ Config file was not created")
            return False
            
    except Exception as e:
        print(f"❌ Config file creation error: {e}")
        return False
    
    # Test client initialization with missing config
    try:
        PushoverClient("/nonexistent/file")
        print("❌ Should have raised ConfigError for missing file")
        return False
    except ConfigError:
        print("✅ ConfigError correctly raised for missing file")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    print("🎉 All basic tests passed!")
    return True


if __name__ == "__main__":
    if run_basic_tests():
        print("\n🧪 Running unittest suite...")
        unittest.main(verbosity=2)
    else:
        print("❌ Basic tests failed, skipping unittest suite")
        exit(1)
