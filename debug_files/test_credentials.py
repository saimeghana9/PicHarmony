import json
import os

def test_credentials():
    credentials_file = 'drive-credentials.json'
    
    if not os.path.exists(credentials_file):
        print("❌ Credentials file not found!")
        print("Please download credentials from: https://console.cloud.google.com/")
        return False
    
    try:
        with open(credentials_file, 'r') as f:
            data = json.load(f)
        
        print("✅ Credentials file found")
        print(f"📁 File structure: {list(data.keys())}")
        
        if 'installed' in data:
            print("✅ This is an 'installed app' credential (correct)")
            client_info = data['installed']
        elif 'web' in data:
            print("⚠️ This is a 'web app' credential (may not work)")
            client_info = data['web']
        else:
            print("❌ Invalid credentials structure")
            return False
        
        print(f"🔑 Client ID: {client_info.get('client_id', 'Not found')}")
        print(f"📧 Auth URI: {client_info.get('auth_uri', 'Not found')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading credentials: {e}")
        return False

if __name__ == '__main__':
    test_credentials()