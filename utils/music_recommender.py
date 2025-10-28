import pandas as pd
import numpy as np
from config import Config

class MusicRecommender:
    def __init__(self, drive_client=None):
        # Use shared drive client or create new one
        if drive_client is None:
            from utils.drive_client import GoogleDriveClient
            self.drive_client = GoogleDriveClient()
        else:
            self.drive_client = drive_client
        self.music_library = self._load_music_library()
        self.match_threshold = 0.6
    
    def _load_music_library(self):
        """Load and validate music library"""
        try:
            music_data = pd.read_csv(Config.MUSIC_DATA_FILE)
            print(f"✅ Loaded {len(music_data)} analyzed songs")
            
            # Validate and clean data
            music_data = self._validate_and_clean_data(music_data)
            return music_data
            
        except Exception as e:
            print(f"❌ Error loading music data: {e}")
            return self._get_sample_library()
    
    def _validate_and_clean_data(self, music_data):
        """Validate music data and ensure all required columns exist"""
        # Ensure filename column exists
        if 'filename' not in music_data.columns:
            if 'name' in music_data.columns:
                music_data['filename'] = music_data['name'].str.replace(' ', '_') + '.mp3'
            else:
                music_data['filename'] = 'unknown_track.mp3'
        
        # Ensure name column exists
        if 'name' not in music_data.columns:
            if 'filename' in music_data.columns:
                music_data['name'] = music_data['filename'].str.replace('.mp3', '').str.replace('_', ' ').str.title()
            else:
                music_data['name'] = 'Unknown Track'
        
        # Standardize mood values
        if 'mood' in music_data.columns:
            music_data['mood'] = music_data['mood'].str.lower().fillna('neutral')
        else:
            music_data['mood'] = 'neutral'
        
        # Standardize energy to numerical 0-1 scale
        if 'energy' in music_data.columns:
            if music_data['energy'].dtype == 'object':
                energy_map = {'low': 0.3, 'medium': 0.6, 'high': 0.9, 'calm': 0.2, 'energetic': 0.8}
                music_data['energy'] = music_data['energy'].map(energy_map).fillna(0.5)
            else:
                music_data['energy'] = music_data['energy'].fillna(0.5)
        else:
            music_data['energy'] = 0.5
        
        # Ensure tempo exists
        if 'tempo' not in music_data.columns:
            music_data['tempo'] = 120
        
        # Ensure genre exists
        if 'genre' not in music_data.columns:
            music_data['genre'] = 'unknown'
        
        # Ensure instruments exists
        if 'instruments' not in music_data.columns:
            music_data['instruments'] = ''
        
        print(f"✅ Validated {len(music_data)} songs with columns: {list(music_data.columns)}")
        return music_data
    
    def get_recommendations(self, image_analysis, num_recommendations=3):
        """Get high-quality music recommendations with validation"""
        scored_songs = []
        
        print(f"🎯 Analyzing image: mood={image_analysis.get('mood')}, energy={image_analysis.get('energy_level')}, brightness={image_analysis.get('brightness')}")
        
        for idx, song in self.music_library.iterrows():
            score, breakdown = self._calculate_match_score(song, image_analysis)
            
            if score >= self.match_threshold:
                scored_songs.append((song.to_dict(), score, breakdown))
        
        if not scored_songs:
            print("⚠️ No high-quality matches found, relaxing threshold...")
            for idx, song in self.music_library.iterrows():
                score, breakdown = self._calculate_match_score(song, image_analysis)
                scored_songs.append((song.to_dict(), score, breakdown))
        
        scored_songs.sort(key=lambda x: x[1], reverse=True)
        recommendations = []
        
        for song, score, breakdown in scored_songs[:num_recommendations]:
            validated_song = self._validate_song_data(song, score)
            if validated_song:
                recommendations.append(validated_song)
                print(f"🎵 Recommended: {validated_song['name']} (Score: {validated_song['match_percentage']}%, Drive ID: {validated_song.get('drive_id', 'MISSING')})")
        
        # Ensure no None entries are returned
        recommendations = [s for s in recommendations if s is not None]
        return recommendations
    
    def _validate_song_data(self, song, match_score):
        """Validate song data and add drive file info safely"""
        try:
            if not song or not isinstance(song, dict):
                print(f"⚠️ Skipping invalid song object: {song}")
                return None
            
            name = song.get('name', 'Unknown Track')
            filename = song.get('filename', 'unknown.mp3')
            
            drive_file_id = self.drive_client.find_music_file(filename)
            
            validated_song = song.copy()
            validated_song['name'] = name
            validated_song['filename'] = filename
            validated_song['drive_id'] = drive_file_id
            validated_song['match_score'] = float(match_score or 0)
            validated_song['match_percentage'] = round(float(match_score or 0) * 100, 1)
            
            return validated_song
            
        except Exception as e:
            print(f"❌ Error validating song {song.get('name', 'UNKNOWN')}: {e}")
            return None
    
    def _calculate_match_score(self, song, image_analysis):
        """Calculate comprehensive match score with detailed breakdown"""
        breakdown = {}
        
        mood_score = self._calculate_mood_score(song, image_analysis)
        breakdown['mood'] = mood_score * 25
        
        energy_score = self._calculate_energy_score(song, image_analysis)
        breakdown['energy'] = energy_score * 25
        
        brightness_score = self._calculate_brightness_score(song, image_analysis)
        breakdown['brightness'] = brightness_score * 20
        
        color_score = self._calculate_color_genre_score(song, image_analysis)
        breakdown['color'] = color_score * 15
        
        instrument_score = self._calculate_instrument_score(song, image_analysis)
        breakdown['instruments'] = instrument_score * 15
        
        total_score = sum(breakdown.values()) / 100
        return total_score, breakdown
    
    # --- Helper scoring functions (unchanged) ---
    def _calculate_mood_score(self, song, image_analysis):
        song_mood = song.get('mood', '').lower()
        image_mood = image_analysis.get('mood', '').lower()
        brightness = image_analysis.get('brightness', 0.5)
        if song_mood == image_mood:
            return 1.0
        mood_compatibility = {
            'happy': ['energetic', 'excited', 'upbeat'],
            'calm': ['peaceful', 'relaxed', 'serene'],
            'mysterious': ['dark', 'moody', 'suspenseful'],
            'energetic': ['happy', 'exciting', 'powerful'],
            'neutral': ['calm', 'balanced']
        }
        if image_mood in mood_compatibility and song_mood in mood_compatibility[image_mood]:
            return 0.8
        if brightness > 0.7 and song_mood in ['happy', 'energetic']:
            return 0.7
        elif brightness < 0.4 and song_mood in ['mysterious', 'calm']:
            return 0.7
        return 0.3
    
    def _calculate_energy_score(self, song, image_analysis):
        song_energy = song.get('energy', 0.5)
        image_energy = image_analysis.get('energy_level', 'medium')
        brightness = image_analysis.get('brightness', 0.5)
        if isinstance(image_energy, str):
            energy_map = {'low': 0.2, 'medium': 0.5, 'high': 0.8, 'calm': 0.3, 'energetic': 0.8}
            image_energy_num = energy_map.get(image_energy.lower(), 0.5)
        else:
            image_energy_num = image_energy
        energy_diff = abs(song_energy - image_energy_num)
        brightness_bonus = 0.0
        if brightness > 0.6 and song_energy > 0.6:
            brightness_bonus = 0.2
        elif brightness < 0.4 and song_energy < 0.4:
            brightness_bonus = 0.2
        return max(0, 1.0 - energy_diff + brightness_bonus)
    
    def _calculate_brightness_score(self, song, image_analysis):
        song_tempo = song.get('tempo', 120)
        brightness = image_analysis.get('brightness', 0.5)
        ideal_tempo_min = 60 + (brightness * 100)
        ideal_tempo_max = ideal_tempo_min + 40
        if ideal_tempo_min <= song_tempo <= ideal_tempo_max:
            return 1.0
        tempo_diff = min(abs(song_tempo - ideal_tempo_min), abs(song_tempo - ideal_tempo_max))
        return max(0, 1.0 - (tempo_diff / 100))
    
    def _calculate_color_genre_score(self, song, image_analysis):
        color_tone = image_analysis.get('color_tone', 'balanced')
        song_genre = song.get('genre', '').lower()
        color_genre_compatibility = {
            'bright': ['pop', 'electronic', 'dance', 'disco', 'funk'],
            'dark': ['rock', 'metal', 'industrial', 'goth', 'ambient'],
            'blue': ['jazz', 'blues', 'r&b', 'soul', 'chillout'],
            'pink': ['pop', 'indie', 'bubblegum', 'synthpop'],
            'warm': ['acoustic', 'folk', 'country', 'reggae'],
            'balanced': []
        }
        if color_tone in color_genre_compatibility:
            compatible_genres = color_genre_compatibility[color_tone]
            if not compatible_genres or song_genre in compatible_genres:
                return 1.0
            else:
                return 0.3
        return 0.7
    
    def _calculate_instrument_score(self, song, image_analysis):
        instruments = song.get('instruments', '').lower()
        image_mood = image_analysis.get('mood', '').lower()
        brightness = image_analysis.get('brightness', 0.5)
        if brightness > 0.6 or image_mood == 'happy':
            happy_instruments = ['guitar', 'piano', 'strings', 'synth', 'brass']
            if any(instr in instruments for instr in happy_instruments):
                return 1.0
        if brightness < 0.4 or image_mood in ['mysterious', 'dark']:
            dark_instruments = ['strings', 'piano', 'synth', 'bass', 'drums']
            if any(instr in instruments for instr in dark_instruments):
                return 1.0
        return 0.7
    
    def _get_sample_library(self):
        """Return robust sample library when no data is available"""
        return pd.DataFrame([
            {
                'filename': 'happy_rock.mp3',
                'name': 'Happy Rock',
                'tempo': 140,
                'energy': 0.8,
                'mood': 'happy',
                'genre': 'rock',
                'instruments': 'guitar, drums'
            },
            {
                'filename': 'calm_piano.mp3',
                'name': 'Calm Piano',
                'tempo': 65,
                'energy': 0.2,
                'mood': 'calm',
                'genre': 'classical',
                'instruments': 'piano'
            },
            {
                'filename': 'mysterious_ambient.mp3',
                'name': 'Mysterious Ambient',
                'tempo': 85,
                'energy': 0.4,
                'mood': 'mysterious',
                'genre': 'ambient',
                'instruments': 'synth, strings'
            }
        ])
