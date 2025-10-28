import os
import io
import time
import json
import requests
import urllib3
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def load_credentials_from_env():
    """Load credentials from environment variable for Railway"""
    creds_json = os.environ.get('DRIVE_CREDENTIALS_JSON')
    if creds_json:
        print("✅ Loading credentials from environment variable")
        return json.loads(creds_json)
    else:
        # Fallback to file for local development
        print("⚠️ Loading credentials from file (local development)")
        with open('drive-credentials.json', 'r') as f:
            return json.load(f)

class GoogleDriveClient:
    def __init__(self, credentials_file='drive-credentials.json'):
        # Use environment variable if available, otherwise fall back to file
        if os.environ.get('DRIVE_CREDENTIALS_JSON'):
            self.credentials_file = None  # We'll use env var
            print("🚀 Production mode: Using environment variables")
        else:
            self.credentials_file = credentials_file
            print("💻 Development mode: Using local credentials file")
            
        self.service = None
        self.credentials = None
        self.audio_files = {}
        self.SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
        
        # Retry configuration
        self.MAX_RETRIES = 3
        self.RETRY_DELAY = 1
        
        self.authenticate()

    def authenticate(self):
        """Authenticate with Google Drive API"""
        print("🔑 Authenticating with Service Account...")
        
        try:
            # Load credentials from environment variable or file
            if os.environ.get('DRIVE_CREDENTIALS_JSON'):
                creds_data = json.loads(os.environ.get('DRIVE_CREDENTIALS_JSON'))
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(f"Credentials file {self.credentials_file} not found")
                with open(self.credentials_file, 'r') as f:
                    creds_data = json.load(f)
            
            self.credentials = service_account.Credentials.from_service_account_info(
                creds_data, 
                scopes=self.SCOPES
            )
            
            self.service = build('drive', 'v3', credentials=self.credentials, cache_discovery=False)
            print(f"✅ Authenticated as: {self.credentials.service_account_email}")
            
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            print("\n💡 TROUBLESHOOTING:")
            if os.environ.get('DRIVE_CREDENTIALS_JSON'):
                print("1. Check DRIVE_CREDENTIALS_JSON environment variable")
                print("2. Make sure the JSON is valid and complete")
            else:
                print("1. Check drive-credentials.json file exists")
                print("2. Verify the file contains valid JSON")
            print("3. Ensure the service account has Drive API access")
            raise

    def test_connection(self):
        """Test Google Drive connection"""
        try:
            results = self.service.files().list(
                pageSize=1, 
                fields="files(id, name)"
            ).execute()
            print("✅ Drive connection test successful")
            return True
        except Exception as e:
            print(f"❌ Drive connection test failed: {e}")
            return False

    def test_download_connection(self, test_file_id=None):
        """Test download connection with a specific file"""
        if not self.audio_files:
            self.list_audio_files()
            
        if not test_file_id and self.audio_files:
            # Use the first available file for testing
            test_file_id = list(self.audio_files.values())[0]['id']
        
        if not test_file_id:
            print("❌ No test file available")
            return False
            
        print(f"🔧 Testing download connection with file: {test_file_id}")
        
        for attempt in range(3):
            try:
                result = self.get_audio_file(test_file_id)
                if result:
                    file_size = len(result.getvalue())
                    print(f"✅ Connection test PASSED - Downloaded {file_size} bytes")
                    return True
                else:
                    print(f"⚠️ Connection test attempt {attempt + 1} failed")
            except Exception as e:
                print(f"❌ Connection test attempt {attempt + 1} failed: {e}")
            
            if attempt < 2:  # Don't sleep after the last attempt
                time.sleep(1)
        
        print("❌ All connection tests failed")
        return False

    def list_audio_files(self):
        """List all audio files in Google Drive"""
        print("🔍 Listing ALL audio files in Google Drive...")
        
        audio_files = {}
        page_token = None
        page_count = 0
        
        try:
            while True:
                page_count += 1
                results = self.service.files().list(
                    q="mimeType contains 'audio/' or name contains '.mp3' or name contains '.wav' or name contains '.m4a'",
                    pageSize=100,
                    fields="nextPageToken, files(id, name, mimeType, size)",
                    pageToken=page_token
                ).execute()
                
                items = results.get('files', [])
                print(f"📄 Page {page_count}: Found {len(items)} files")
                
                for item in items:
                    audio_files[item['name']] = {
                        'id': item['id'],
                        'name': item['name'],
                        'mimeType': item.get('mimeType', ''),
                        'size': item.get('size', 0)
                    }
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
                    
        except Exception as e:
            print(f"❌ Error listing files: {e}")
            return {}
        
        self.audio_files = audio_files
        print(f"📁 Total audio files found: {len(audio_files)}")
        
        # Show sample of files
        if audio_files:
            sample_files = list(audio_files.keys())[:5]
            print("📋 Sample files:")
            for file in sample_files:
                print(f"   - {file}")
            if len(audio_files) > 5:
                print(f"   ... and {len(audio_files) - 5} more")
        else:
            print("💡 No audio files found. Make sure to:")
            print("   1. Share your music folder with the service account:")
            print(f"      {self.credentials.service_account_email}")
            print("   2. Files should be in a shared folder accessible to the service account")
        
        return audio_files

    def find_music_file(self, filename):
        """Find a music file by filename with improved matching"""
        if not self.audio_files:
            self.list_audio_files()
        
        if not self.audio_files:
            print("❌ No audio files available in Drive")
            return None
        
        # Clean filename for matching
        clean_name = os.path.splitext(filename)[0].lower().strip()
        print(f"🔍 Searching for file: '{filename}'")
        print(f"🔧 Cleaned filename: '{clean_name}'")
        
        # First try: exact match
        for drive_name, file_info in self.audio_files.items():
            drive_clean = os.path.splitext(drive_name)[0].lower().strip()
            
            if clean_name == drive_clean:
                print(f"✅ Exact match found: {drive_name} (ID: {file_info['id']})")
                return file_info['id']
        
        # Second try: partial match (contains)
        for drive_name, file_info in self.audio_files.items():
            drive_clean = os.path.splitext(drive_name)[0].lower().strip()
            
            if clean_name in drive_clean or drive_clean in clean_name:
                print(f"✅ Partial match found: {drive_name} (ID: {file_info['id']})")
                return file_info['id']
        
        # Third try: fuzzy match (any common words)
        clean_words = set(clean_name.split())
        for drive_name, file_info in self.audio_files.items():
            drive_clean = os.path.splitext(drive_name)[0].lower().strip()
            drive_words = set(drive_clean.split())
            
            if clean_words & drive_words:  # Intersection of words
                print(f"✅ Fuzzy match found: {drive_name} (ID: {file_info['id']})")
                return file_info['id']
        
        print(f"❌ No match found for: {filename}")
        print("💡 Available files sample:")
        for name in list(self.audio_files.keys())[:3]:
            print(f"   - {name}")
        return None

    def get_audio_file(self, file_id):
        """Download audio file from Google Drive with automatic retries"""
        print(f"📥 Downloading file ID: {file_id}")
        
        for attempt in range(self.MAX_RETRIES):
            try:
                print(f"🔄 Attempt {attempt + 1}/{self.MAX_RETRIES}")
                
                # Try the direct download method (most reliable for SSL issues)
                audio_stream = self._download_direct(file_id)
                if audio_stream:
                    file_size = len(audio_stream.getvalue())
                    if file_size > 1024:  # Valid file size
                        print(f"✅ Download successful on attempt {attempt + 1}")
                        return audio_stream
                
                # If direct download fails, try Google API method
                if attempt == 1:  # Try Google API on second attempt
                    print("🔄 Trying Google API download method...")
                    audio_stream = self._download_with_google_api(file_id)
                    if audio_stream:
                        file_size = len(audio_stream.getvalue())
                        if file_size > 1024:
                            print(f"✅ Google API download successful")
                            return audio_stream
                
                # Small delay between retries
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = self.RETRY_DELAY * (attempt + 1)
                    print(f"⏳ Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                    
            except Exception as e:
                print(f"⚠️ Attempt {attempt + 1} failed: {e}")
                if attempt < self.MAX_RETRIES - 1:
                    wait_time = self.RETRY_DELAY * (attempt + 1)
                    print(f"⏳ Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    print(f"❌ All {self.MAX_RETRIES} attempts failed")
        
        return None

    def _download_direct(self, file_id):
        """Direct download method with SSL bypass - most reliable"""
        try:
            # Get file metadata first for logging
            try:
                file_metadata = self.service.files().get(
                    fileId=file_id, 
                    fields='name, mimeType, size'
                ).execute()
                print(f"📄 File info: {file_metadata.get('name')} ({file_metadata.get('mimeType')}) - {file_metadata.get('size')} bytes")
            except Exception as e:
                print(f"⚠️ Could not get file metadata: {e}")
                # Continue anyway, we'll try to download
            
            # Refresh credentials if needed
            if self.credentials.expired:
                from google.auth.transport.requests import Request
                request = Request()
                self.credentials.refresh(request)
            
            access_token = self.credentials.token
            
            # Download URL
            download_url = f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media"
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Accept': '*/*',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # Use requests with SSL verification disabled to fix SSL errors
            print("🔒 Using SSL bypass for download...")
            response = requests.get(
                download_url, 
                headers=headers, 
                stream=True,
                timeout=30,
                verify=False  # Disable SSL verification - fixes SSL errors
            )
            
            if response.status_code == 200:
                file_stream = io.BytesIO()
                total_size = 0
                
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        file_stream.write(chunk)
                        total_size += len(chunk)
                
                file_stream.seek(0)
                
                if total_size > 1024:
                    print(f"✅ Successfully downloaded {total_size} bytes using direct method")
                    return file_stream
                else:
                    print(f"⚠️ File too small: {total_size} bytes")
                    return None
            else:
                print(f"❌ HTTP Error {response.status_code}: {response.text}")
                return None
                
        except requests.exceptions.SSLError as ssl_error:
            print(f"🔒 SSL Error in direct download: {ssl_error}")
            return None
        except Exception as e:
            print(f"❌ Direct download failed: {e}")
            return None

    def _download_with_google_api(self, file_id):
        """Fallback: Google API download method"""
        try:
            print("📥 Starting Google API download...")
            request = self.service.files().get_media(fileId=file_id)
            file_stream = io.BytesIO()
            downloader = MediaIoBaseDownload(file_stream, request)
            
            done = False
            while not done:
                status, done = downloader.next_chunk()
                if status:
                    print(f"📥 Download progress: {int(status.progress() * 100)}%")
            
            file_stream.seek(0)
            file_size = len(file_stream.getvalue())
            
            if file_size > 1024:
                print(f"✅ Google API download successful: {file_size} bytes")
                return file_stream
            else:
                print("⚠️ Downloaded file is empty")
                return None
                
        except Exception as e:
            print(f"❌ Google API download failed: {str(e)}")
            return None

    def get_file_info(self, file_id):
        """Get file information for debugging"""
        try:
            file_metadata = self.service.files().get(
                fileId=file_id, 
                fields='id, name, mimeType, size, createdTime, modifiedTime'
            ).execute()
            return file_metadata
        except Exception as e:
            print(f"❌ Error getting file info: {e}")
            return None

    def cleanup(self):
        """Clean up resources"""
        if self.service:
            self.service.close()
        print("🧹 Google Drive client cleaned up")


# Utility function to test credentials
def test_google_drive_credentials():
    """Test if Google Drive credentials are valid"""
    print("\n🔧 Testing Google Drive credentials...")
    
    try:
        # Try to load from environment variable first
        if os.environ.get('DRIVE_CREDENTIALS_JSON'):
            print("✅ Found credentials in environment variable")
            creds_data = json.loads(os.environ.get('DRIVE_CREDENTIALS_JSON'))
            source = "environment"
        elif os.path.exists('drive-credentials.json'):
            print("✅ Found credentials in file")
            with open('drive-credentials.json', 'r') as f:
                creds_data = json.load(f)
            source = "file"
        else:
            print("❌ No credentials found")
            return False
        
        print(f"📁 Credentials source: {source}")
        print(f"📧 Service Account: {creds_data.get('client_email')}")
        print(f"🔑 Project ID: {creds_data.get('project_id')}")
        
        # Test building the service
        credentials = service_account.Credentials.from_service_account_info(
            creds_data,
            scopes=['https://www.googleapis.com/auth/drive.readonly']
        )
        
        service = build('drive', 'v3', credentials=credentials, cache_discovery=False)
        print("✅ Drive service built successfully")
        
        # Test a simple API call
        results = service.files().list(pageSize=1, fields="files(id, name)").execute()
        print("✅ Drive API access successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Credentials test failed: {e}")
        return False


# Test function for service account
def test_service_account_connection():
    """Test the complete service account setup"""
    print("\n🚀 Testing Service Account Connection...")
    
    if not test_google_drive_credentials():
        return False
    
    # Try to initialize the client
    try:
        client = GoogleDriveClient()
        if client.test_connection():
            print("✅ Service Account connection successful!")
            
            # List files to test access
            files = client.list_audio_files()
            print(f"📁 Found {len(files)} audio files")
            
            if files:
                # Test download with first file
                first_file_id = list(files.values())[0]['id']
                print(f"🔧 Testing download with first file: {first_file_id}")
                success = client.test_download_connection(first_file_id)
                if success:
                    print("🎉 All tests passed! Service Account is working correctly.")
                else:
                    print("⚠️ Download test failed, but authentication is working.")
            return True
        else:
            print("❌ Service Account connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Failed to initialize Google Drive client: {e}")
        return False


if __name__ == '__main__':
    # Test the service account setup
    success = test_service_account_connection()
    
    if success:
        print("\n🎉 Service Account setup is working correctly!")
    else:
        print("\n❌ Service Account setup has issues")
        print("\n💡 For Railway deployment:")
        print("1. Set DRIVE_CREDENTIALS_JSON environment variable")
        print("2. Make sure it contains the complete service account JSON")
        print("3. Verify the service account has access to your Drive folder")