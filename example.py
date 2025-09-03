#!/usr/bin/env python3
"""
Example usage of py-pushover package

This script demonstrates various ways to use the py-pushover library.
Make sure you have your ~/.pushover configuration file set up first.
"""

from pypushover import PushoverClient, PushoverError, create_config_file
import sys


def main():
    """Main example function"""
    
    # Check if user wants to create config file
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        user_key = input("Enter your Pushover user key: ").strip()
        app_token = input("Enter your Pushover app token: ").strip()
        
        try:
            create_config_file(user_key, app_token)
            print("✅ Configuration file created at ~/.pushover")
            print("You can now run this script without --setup flag")
            return
        except Exception as e:
            print(f"❌ Error creating config file: {e}")
            return
    
    try:
        # Initialize client
        print("🚀 Initializing Pushover client...")
        client = PushoverClient()
        
        # Validate user
        print("🔍 Validating user...")
        validation = client.validate_user()
        if validation.get("status") == 1:
            print("✅ User validation successful!")
            devices = validation.get("devices", [])
            if devices:
                print(f"📱 Available devices: {', '.join(devices)}")
        else:
            print("❌ User validation failed!")
            return
        
        # Send a simple test message
        print("📬 Sending test message...")
        result = client.send_message(
            message="Hello from py-pushover! 🎉",
            title="Test Notification"
        )
        
        if result.get("status") == 1:
            print("✅ Message sent successfully!")
            print(f"📄 Request ID: {result.get('request')}")
        
        # Demonstrate different priority levels
        print("🔔 Sending priority examples...")
        
        # Low priority
        client.send_message(
            "This is a low priority message (no sound)",
            title="Low Priority",
            priority=-1
        )
        
        # High priority  
        client.send_message(
            "This is a high priority message!",
            title="High Priority",
            priority=1
        )
        
        # Message with URL
        client.send_message(
            "Check out this cool Python package for Pushover notifications!",
            title="py-pushover",
            url="https://github.com/matthewgson/py-pushover",
            url_title="View on GitHub"
        )
        
        # HTML formatted message
        client.send_message(
            "<b>Bold text</b>, <i>italic text</i>, and <u>underlined text</u>",
            title="HTML Formatting",
            html=True
        )
        
        # Get available sounds
        print("🎵 Getting available sounds...")
        sounds = client.get_sounds()
        print(f"Available sounds: {list(sounds.keys())[:5]}...")  # Show first 5
        
        # Send with custom sound
        client.send_message(
            "This message has a custom sound!",
            title="Custom Sound",
            sound="cashregister"
        )
        
        print("🎉 All examples completed successfully!")
        
    except PushoverError as e:
        print(f"❌ Pushover error: {e}")
        if "--setup" not in sys.argv:
            print("💡 Try running with --setup flag to configure credentials")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    main()
