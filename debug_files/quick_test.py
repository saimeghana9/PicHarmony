import threading
import time
import requests
from utils.drive_client import GoogleDriveClient
from App import app  # Import your Flask app

def start_flask_app():
    """Start Flask app in a thread"""
    print("🚀 Starting Flask app...")
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)

def test_audio():
    """Test audio after Flask app starts"""
    # Wait for Flask to start
    time.sleep(3)
    
    drive_client = GoogleDriveClient()
    test_file = "happy-rock-165132.mp3"
    
    print(f"🔍 Testing: {test_file}")
    file_id = drive_client.find_music_file(test_file)
    
    if file_id:
        print(f"✅ File ID: {file_id}")
        
        # Test Flask endpoint
        try:
            response = requests.get(f"http://localhost:5000/play/{file_id}", timeout=10)
            print(f"📡 Flask response: {response.status_code}")
            
            if response.status_code == 200:
                print("🎉 SUCCESS! Audio streaming is working!")
                print(f"📦 Received: {len(response.content)} bytes")
                return True
            else:
                print(f"❌ Flask error: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Flask request failed: {e}")
            return False
    else:
        print("❌ File not found")
        return False

if __name__ == "__main__":
    # Start Flask in a separate thread
    flask_thread = threading.Thread(target=start_flask_app)
    flask_thread.daemon = True
    flask_thread.start()
    
    # Test audio
    success = test_audio()
    
    if success:
        print("\n🎊 ALL SYSTEMS GO! Your audio playback is working!")
        print("💡 Keep the Flask app running and visit: http://localhost:5000")
    else:
        print("\n🔧 There's still an issue. Let's debug further...")
    
    # Keep the app running for a bit
    time.sleep(5)