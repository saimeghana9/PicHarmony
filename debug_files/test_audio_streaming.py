from utils.drive_client import GoogleDriveClient
import requests

def test_audio_streaming():
    drive_client = GoogleDriveClient()
    
    # Test files that should work
    test_files = [
        "happy-rock-165132.mp3",
        "rock-thunder-rock-music-background-336548.mp3",
        "inspiring-violin-music-background-300812.mp3"
    ]
    
    print("🎵 Testing audio streaming...")
    
    for test_file in test_files:
        print(f"\n🔍 Testing: {test_file}")
        file_id = drive_client.find_music_file(test_file)
        
        if file_id:
            print(f"✅ File ID: {file_id}")
            
            # Test downloading from Drive
            audio_stream = drive_client.get_audio_file(file_id)
            if audio_stream:
                file_size = len(audio_stream.getvalue())
                print(f"✅ Drive download: {file_size} bytes")
                
                # Test Flask streaming endpoint
                try:
                    flask_url = f"http://localhost:5000/play/{file_id}"
                    print(f"🌐 Testing Flask endpoint: {flask_url}")
                    
                    response = requests.get(flask_url, stream=True, timeout=30)
                    print(f"📡 Flask response: {response.status_code}")
                    
                    if response.status_code == 200:
                        content_length = response.headers.get('Content-Length')
                        content_type = response.headers.get('Content-Type')
                        print(f"✅ Headers - Type: {content_type}, Size: {content_length}")
                        
                        # Check if we get actual audio data
                        content = response.content
                        print(f"✅ Received: {len(content)} bytes from Flask")
                        
                        if len(content) > 1000:  # Should be more than 1KB
                            print("✅ Audio streaming WORKS!")
                        else:
                            print("❌ Audio stream too small - might be empty")
                    else:
                        print(f"❌ Flask error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Flask request failed: {e}")
            else:
                print("❌ Drive download failed")
        else:
            print("❌ File not found")

if __name__ == "__main__":
    test_audio_streaming()