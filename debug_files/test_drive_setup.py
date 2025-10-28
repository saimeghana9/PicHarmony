import os
from google.oauth2 import service_account
from googleapiclient.discovery import build

def test_service_account():
    credentials_file = 'drive-credentials.json'
    
    if not os.path.exists(credentials_file):
        print("❌ Credentials file not found")
        return False
    
    try:
        # Load service account credentials
        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        
        print(f"✅ Service Account: {credentials.service_account_email}")
        print(f"📁 Project ID: {credentials.project_id}")
        
        # Build the service
        service = build('drive', 'v3', credentials=credentials, cache_discovery=False)
        
        # Test listing files
        results = service.files().list(
            pageSize=5,
            fields="files(id, name)"
        ).execute()
        
        files = results.get('files', [])
        print(f"✅ Found {len(files)} files in Drive")
        
        for file in files:
            print(f"   - {file['name']} ({file['id']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    test_service_account()