from utils.drive_client import GoogleDriveClient
from utils.music_recommender import MusicRecommender
from utils.image_analyzer import ImageAnalyzer
import pandas as pd

def debug_recommender():
    drive_client = GoogleDriveClient()
    music_recommender = MusicRecommender(drive_client)
    image_analyzer = ImageAnalyzer()
    
    # Test with a sample image analysis
    print("🧪 Testing music recommender with sample image...")
    sample_analysis = {
        'mood': 'happy',
        'energy_level': 'medium', 
        'brightness': 0.7,
        'color_tone': 'bright'
    }
    
    print("🎵 Getting recommendations...")
    recommendations = music_recommender.get_recommendations(sample_analysis, num_recommendations=5)
    
    print(f"\n📊 Recommendation Results:")
    print(f"Total recommendations: {len(recommendations)}")
    
    for i, song in enumerate(recommendations):
        print(f"\n#{i+1}: {song['name']}")
        print(f"   Drive ID: {song.get('drive_id', 'MISSING')}")
        print(f"   Match Score: {song.get('match_score', 'N/A')}")
        print(f"   Filename: {song.get('filename', 'N/A')}")
        
        # Test if we can actually find this file
        if not song.get('drive_id'):
            print(f"   🔍 Manually searching for: {song.get('filename')}")
            manual_id = drive_client.find_music_file(song.get('filename'))
            print(f"   🎯 Manual search result: {manual_id}")

if __name__ == "__main__":
    debug_recommender()