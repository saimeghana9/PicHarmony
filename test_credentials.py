# test_credentials.py
import os
import json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

def test_credentials_file():
    print("🔍 Testing credentials file...")
    
    try:
        with open('drive-credentials.json', 'r') as f:
            data = json.load(f)
        
        print("✅ Valid JSON structure")
        print(f"📧 Service Account: {data.get('client_email')}")
        print(f"🔑 Project ID: {data.get('project_id')}")
        print(f"📝 Type: {data.get('type')}")
        
        # Check if private key is complete
        private_key = data.get('private_key', '')
        if private_key:
            if private_key.startswith('-----BEGIN PRIVATE KEY-----') and private_key.endswith('-----END PRIVATE KEY-----\n'):
                print("✅ Private key format looks correct")
            else:
                print("⚠️ Private key format may be incomplete")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading credentials: {e}")
        return False

def test_authentication():
    print("\n🔑 Testing authentication...")
    
    try:
        credentials = service_account.Credentials.from_service_account_file(
            'drive-credentials.json',
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        
        print(f"✅ Service account loaded: {credentials.service_account_email}")
        return credentials
        
    except Exception as e:
        print(f"❌ Authentication failed: {e}")
        return None

def test_drive_connection(credentials):
    print("\n🌐 Testing Drive connection...")
    
    try:
        service = build('drive', 'v3', credentials=credentials, cache_discovery=False)
        
        # Test a simple API call
        results = service.files().list(
            pageSize=5,
            fields="files(id, name, mimeType)",
            q="mimeType contains 'audio/' or name contains '.mp3'"
        ).execute()
        
        files = results.get('files', [])
        print(f"✅ Drive connection successful!")
        print(f"📁 Found {len(files)} audio files")
        
        for file in files:
            print(f"   - {file['name']} ({file['id']})")
        
        return service, files
        
    except HttpError as e:
        print(f"❌ Drive API error: {e}")
        return None, []
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return None, []

def check_folder_sharing(service, service_account_email):
    print(f"\n📂 Checking folder sharing for: {service_account_email}")
    
    try:
        # Search for shared folders
        results = service.files().list(
            q=f"sharedWithMe=true and mimeType='application/vnd.google-apps.folder'",
            pageSize=5,
            fields="files(id, name, owners)"
        ).execute()
        
        folders = results.get('files', [])
        
        if folders:
            print("✅ Found shared folders:")
            for folder in folders:
                print(f"   - {folder['name']} (ID: {folder['id']})")
        else:
            print("⚠️ No shared folders found")
            print("\n💡 IMPORTANT: You need to share your music folder with the service account:")
            print(f"   1. Go to Google Drive")
            print(f"   2. Right-click your music folder → Share")
            print(f"   3. Add this email: {service_account_email}")
            print(f"   4. Give 'Viewer' permissions")
        
        return folders
        
    except Exception as e:
        print(f"❌ Error checking sharing: {e}")
        return []

def main():
    print("🎵 Google Drive Setup Test")
    print("=" * 50)
    
    # Step 1: Test credentials file
    if not test_credentials_file():
        return
    
    # Step 2: Test authentication
    credentials = test_authentication()
    if not credentials:
        return
    
    # Step 3: Test Drive connection
    service, files = test_drive_connection(credentials)
    if not service:
        return
    
    # Step 4: Check folder sharing
    check_folder_sharing(service, credentials.service_account_email)
    
    print("\n" + "=" * 50)
    
    if files:
        print("🎉 Setup looks good! You should be able to run your app.")
        print("💡 If audio files aren't playing, make sure they're in a shared folder.")
    else:
        print("⚠️ No audio files found. Make sure to:")
        print("   1. Share your music folder with the service account")
        print("   2. The folder should contain .mp3 files")
        print("   3. Run the app again after sharing")

if __name__ == '__main__':
    main()