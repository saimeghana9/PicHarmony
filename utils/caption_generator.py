import random

class CaptionGenerator:
    def __init__(self):
        self.object_captions = self._initialize_object_captions()
        self.color_captions = self._initialize_color_captions()
        self.mood_captions = self._initialize_mood_captions()
        self.music_captions = self._initialize_music_captions()
    
    def generate_caption(self, image_analysis, song):
        """Generate caption based on ACTUAL image analysis and song data"""
        # Use ACTUAL detected objects from image analysis, not simulated ones
        detected_objects = image_analysis.get('detected_objects', [])
        color_tone = image_analysis.get('color_tone', 'balanced')
        mood = image_analysis.get('mood', 'neutral')
        brightness = image_analysis.get('brightness', 0.5)
        
        # Get song attributes for music-aware captions
        song_mood = song.get('mood', '').lower() if song else ''
        song_tempo = song.get('tempo', 0) if song else 0
        song_genre = song.get('genre', '').lower() if song else ''
        
        # Build caption parts
        caption_parts = []
        
        # 1. Object-based part (ONLY if objects are actually detected)
        if detected_objects and any(obj in self.object_captions for obj in detected_objects):
            obj_caption = self._get_object_caption(detected_objects)
            if obj_caption:
                caption_parts.append(obj_caption)
        
        # 2. Music-based part (connect image mood with song attributes)
        music_caption = self._get_music_caption(mood, song_mood, song_tempo, song_genre)
        if music_caption:
            caption_parts.append(music_caption)
        
        # 3. Color/lighting based part
        color_caption = self._get_color_caption(color_tone, brightness, mood)
        if color_caption:
            caption_parts.append(color_caption)
        
        # Combine parts creatively
        if caption_parts:
            caption = self._combine_caption_parts(caption_parts)
        else:
            # Fallback that doesn't assume dark/mysterious
            caption = self._get_fallback_caption(mood, brightness)
        
        # Add music and app hashtags
        caption += f" #PicHarmony #EveryPictureHasASoundtrack"
        
        return caption
    
    def _initialize_music_captions(self):
        """Initialize music-based caption templates that connect image and song"""
        return {
            'happy_fast': [
                "Good vibes and great rhythms! 🎵✨",
                "The energy in this track matches the moment! ⚡🎶",
                "Upbeat sounds for bright moments! 🌟🎵"
            ],
            'happy_rock': [
                "Rocking out to good times! 🎸🤘",
                "Guitar riffs and good vibes! 🎸✨",
                "This rock track sets the perfect mood! 🎸🎵"
            ],
            'calm_slow': [
                "Chill vibes and smooth melodies. 🎶🌿",
                "Perfect soundtrack for a peaceful moment. 🎵✨",
                "Letting the music wash over like a gentle wave. 🎶🌊"
            ],
            'mysterious_dark': [
                "Where shadows dance to mysterious beats. 🌑🎵",
                "Dark tones meet deeper melodies. 🌑🎶",
                "The night has its own soundtrack. 🌙🎵"
            ],
            'energetic': [
                "Feeling the energy in every beat! ⚡🎵",
                "This track pumps life into the moment! 💥🎶",
                "High-energy sounds for dynamic scenes! 🚀🎵"
            ]
        }
    
    def _initialize_object_captions(self):
        """Initialize object-based caption templates"""
        return {
            'chair': [
                "Chair for my back and for you? 🪑",
                "Found the perfect spot to sit and vibe. 🪑✨",
                "This chair has seen more thoughts than people. 🪑💭"
            ],
            'plant': [
                "Growing like my playlist - wild and free. 🌿🎵",
                "Photosynthesis and good vibes. 🌿☀️",
                "This plant and I share the same energy. 🌿⚡"
            ],
            'window': [
                "Views outside, music inside. 🪟🎶",
                "Window to the world, soundtrack to the soul. 🪟💫",
            ],
            'book': [
                "Between the pages and the beats. 📖🎵",
                "This story needs a soundtrack. 📖✨",
            ],
            'coffee': [
                "Brewed to perfection, just like this moment. ☕✨",
                "Coffee in hand, music in soul. ☕🎵",
            ]
        }
    
    def _initialize_color_captions(self):
        """Initialize color-based caption templates"""
        return {
            'pink': [
                "Painting the world pink, one note at a time. 🌸🎵",
                "In a pink haze with the perfect soundtrack. 🌸💖",
            ],
            'blue': [
                "Feeling blue never sounded so good. 💙🎵",
                "Diving into deep blue melodies. 💙🌊",
            ],
            'bright': [
                "Shining brighter than my future. ✨🌟",
                "Lighting up the room with good vibes. ✨💡",
                "Sunshine and sweet melodies. ☀️🎵"
            ],
            'dark': [
                "Mysterious shadows and deeper melodies. 🌑🎵",
                "In the dark, the music speaks louder. 🌑🔊",
                "Night vibes with the perfect soundtrack. 🌙🎶"
            ]
        }
    
    def _initialize_mood_captions(self):
        """Initialize mood-based caption templates"""
        return {
            'happy': [
                "Happiness is a choice and this soundtrack. 😄🎵",
                "Good vibes only - and this track proves it. 😄✨",
            ],
            'calm': [
                "Peaceful mind, perfect music. 🧘‍♀️🎵",
                "Calm waters and smoother melodies. 🧘‍♀️🌊",
            ],
            'mysterious': [
                "Some mysteries are better with music. 🕵️‍♀️🎵",
                "The plot thickens, and so does the bass. 🕵️‍♀️🎶",
            ],
            'energetic': [
                "Feeling the energy in every beat! ⚡🎵",
                "This track gets me moving! 💃🎶",
            ]
        }
    
    def _get_object_caption(self, objects):
        """Get caption for ACTUALLY detected objects"""
        for obj in objects:
            if obj in self.object_captions:
                return random.choice(self.object_captions[obj])
        return None
    
    def _get_music_caption(self, image_mood, song_mood, song_tempo, song_genre):
        """Get caption that connects image mood with song attributes"""
        # Happy rock song with bright image
        if song_mood == 'happy' and song_genre == 'rock' and image_mood != 'dark':
            return random.choice(self.music_captions['happy_rock'])
        
        # Fast, energetic song
        elif song_tempo > 120 and image_mood in ['happy', 'energetic']:
            return random.choice(self.music_captions['happy_fast'])
        
        # Calm, slow song
        elif song_tempo < 90 and image_mood in ['calm', 'peaceful']:
            return random.choice(self.music_captions['calm_slow'])
        
        # Dark/mysterious image
        elif image_mood == 'dark' or image_mood == 'mysterious':
            return random.choice(self.music_captions['mysterious_dark'])
        
        # Energetic default
        elif song_tempo > 100:
            return random.choice(self.music_captions['energetic'])
        
        return None
    
    def _get_color_caption(self, color_tone, brightness, mood):
        """Get caption based on color tone and mood"""
        # Don't force dark captions for bright images
        if brightness > 0.7 and mood != 'dark':
            return random.choice(self.color_captions['bright'])
        elif brightness < 0.3:
            return random.choice(self.color_captions['dark'])
        elif color_tone in self.color_captions:
            return random.choice(self.color_captions[color_tone])
        return None
    
    def _get_fallback_caption(self, mood, brightness):
        """Get appropriate fallback caption based on actual mood"""
        if mood in self.mood_captions:
            return random.choice(self.mood_captions[mood])
        elif brightness > 0.7:
            return "Capturing the light with perfect sounds. 📸🎵"
        else:
            return "This moment found its soundtrack. 📸🎶"
    
    def _combine_caption_parts(self, caption_parts):
        """Combine caption parts creatively"""
        if len(caption_parts) >= 2:
            return f"{caption_parts[0]} {caption_parts[1]}"
        elif caption_parts:
            return caption_parts[0]
        else:
            return "Capturing moments, creating memories. 📸✨"