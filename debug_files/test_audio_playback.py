from utils.drive_client import GoogleDriveClient
import requests

def test_audio_playback():
    drive_client = GoogleDriveClient()
    
    # Test with a known file
    test_file = "happy-rock-165132.mp3"
    print(f"🎵 Testing audio playback for: {test_file}")
    
    # Get the file ID
    file_id = drive_client.find_music_file(test_file)
    if not file_id:
        print("❌ File not found")
        return False
    
    print(f"✅ File ID: {file_id}")
    
    # Test downloading the file
    audio_stream = drive_client.get_audio_file(file_id)
    if not audio_stream:
        print("❌ Could not download audio file")
        return False
    
    print(f"✅ Audio stream size: {len(audio_stream.getvalue())} bytes")
    
    # Test Flask playback endpoint (if app is running)
    try:
        response = requests.get(f"http://localhost:5000/play/{file_id}", stream=True)
        if response.status_code == 200:
            print("✅ Flask playback endpoint working!")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Length: {response.headers.get('content-length')}")
        else:
            print(f"❌ Flask playback failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"⚠️ Could not test Flask endpoint: {e}")
        print("   Make sure Flask app is running on localhost:5000")
    
    return True

if __name__ == "__main__":
    test_audio_playback()