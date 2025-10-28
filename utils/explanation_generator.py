import random

class ExplanationGenerator:
    def generate_explanation(self, image_analysis, song, caption):
        """Generate accurate explanation that connects actual image and song attributes"""
        
        # Get actual image attributes (with defaults)
        mood = image_analysis.get('mood', 'neutral')
        energy = image_analysis.get('energy_level', 'medium')
        color_tone = image_analysis.get('color_tone', 'balanced')
        brightness = image_analysis.get('brightness', 0.5)
        detected_objects = image_analysis.get('detected_objects', [])
        
        # Get song attributes
        song_name = song.get('name', 'this track')
        genre = song.get('genre', '').lower()
        instruments = song.get('instruments', '')
        tempo = song.get('tempo', 0)
        song_mood = song.get('mood', '').lower()
        
        # Choose explanation based on ACTUAL matching attributes
        explanation = self._generate_dynamic_explanation(
            mood, energy, color_tone, brightness, detected_objects,
            song_name, genre, instruments, tempo, song_mood, caption
        )
        
        return explanation
    
    def _generate_dynamic_explanation(self, image_mood, image_energy, color_tone, 
                                   brightness, detected_objects, song_name, 
                                   genre, instruments, tempo, song_mood, caption):
        """Generate explanation based on actual matches between image and song"""
        
        # Case 1: Happy song with bright image
        if song_mood == 'happy' and brightness > 0.6:
            templates = [
                f"The vibrant energy of '{song_name}' perfectly matches the bright, lively atmosphere of your image. "
                f"The {genre} beat and {instruments} create an uplifting vibe that complements the {color_tone} tones. "
                f"Your caption '{caption}' captures this joyful moment beautifully.",
                
                f"We selected '{song_name}' because its cheerful {genre} rhythm enhances the positive energy in your photo. "
                f"The {instruments} and upbeat tempo of {tempo} BPM mirror the bright, {color_tone}-toned scene. "
                f"Your caption '{caption}' adds the perfect personal touch to this happy moment."
            ]
            return random.choice(templates)
        
        # Case 2: Rock song with energetic image
        elif genre == 'rock' and image_energy in ['high', 'energetic']:
            templates = [
                f"The raw energy of '{song_name}' complements the dynamic feel of your image. "
                f"As a {genre} track featuring {instruments}, it amplifies the {image_mood} atmosphere with its driving rhythm. "
                f"Your caption '{caption}' perfectly expresses this powerful combination.",
                
                f"Your image's {image_energy} energy called for something powerful, and '{song_name}' delivers. "
                f"The {genre} arrangement with its {instruments} creates an intense soundscape that matches the {color_tone} tones. "
                f"Your caption '{caption}' ties everything together with style."
            ]
            return random.choice(templates)
        
        # Case 3: Calm song with peaceful image
        elif song_mood in ['calm', 'peaceful'] and image_mood in ['calm', 'peaceful']:
            templates = [
                f"The serene atmosphere of your {color_tone}-toned image finds its perfect match in '{song_name}'. "
                f"The gentle {genre} melody and soothing {instruments} create a tranquil soundscape. "
                f"Your caption '{caption}' beautifully articulates this peaceful moment.",
                
                f"For this calming scene with its soft {color_tone} palette, '{song_name}' provides the ideal soundtrack. "
                f"The {genre} composition with its delicate {instruments} mirrors the peaceful {image_mood} atmosphere. "
                f"Your caption '{caption}' adds a poetic touch to the serenity."
            ]
            return random.choice(templates)
        
        # Case 4: Actually dark/mysterious image
        elif (image_mood in ['dark', 'mysterious'] or brightness < 0.4) and song_mood in ['mysterious', 'dark']:
            templates = [
                f"The mysterious quality of your {color_tone}-toned image pairs intriguingly with '{song_name}'. "
                f"The {genre} arrangement with its {instruments} builds atmospheric depth. "
                f"Your caption '{caption}' adds another layer to this enigmatic scene.",
                
                f"Your image's shadowy {color_tone} tones inspired us to select '{song_name}'. "
                f"This {genre} track with its compelling {instruments} creates the perfect mood for contemplation. "
                f"Your caption '{caption}' beautifully hints at the stories within this frame."
            ]
            return random.choice(templates)
        
        # Case 5: Fast tempo with energetic image
        elif tempo > 120 and image_energy in ['high', 'medium']:
            templates = [
                f"The high-energy rhythm of '{song_name}' matches the dynamic feel of your image. "
                f"With a tempo of {tempo} BPM and vibrant {instruments}, this {genre} track amplifies the {image_mood} atmosphere. "
                f"Your caption '{caption}' captures the lively spirit of this moment.",
                
                f"We chose '{song_name}' for its energetic {tempo} BPM tempo that complements your image's {image_energy} energy. "
                f"The {genre} style with {instruments} creates a vibrant soundscape for the {color_tone}-toned scene. "
                f"Your caption '{caption}' adds personal flair to this dynamic combination."
            ]
            return random.choice(templates)
        
        # Case 6: Object-specific explanations (only if objects are actually detected)
        elif detected_objects and any(obj in ['chair', 'plant', 'window', 'book', 'coffee'] for obj in detected_objects):
            obj_mention = self._get_object_mention(detected_objects)
            templates = [
                f"{obj_mention} in your image inspired the selection of '{song_name}'. "
                f"The {genre} vibe with its {instruments} creates a perfect atmosphere. "
                f"Your caption '{caption}' adds a personal touch to this scene.",
                
                f"We matched '{song_name}' to your image featuring {obj_mention}. "
                f"The {song_mood} {genre} track with {instruments} enhances the {color_tone}-toned setting. "
                f"Your caption '{caption}' beautifully completes the story."
            ]
            return random.choice(templates)
        
        # Case 7: Generic but accurate fallback
        else:
            return self._get_accurate_fallback(song_name, genre, instruments, tempo, 
                                             image_mood, color_tone, caption)
    
    def _get_object_mention(self, detected_objects):
        """Get natural language mention of detected objects"""
        objects = [obj for obj in detected_objects if obj in ['chair', 'plant', 'window', 'book', 'coffee']]
        if not objects:
            return "The composition"
        
        if len(objects) == 1:
            return f"The {objects[0]}"
        elif len(objects) == 2:
            return f"The {objects[0]} and {objects[1]}"
        else:
            return f"The {', '.join(objects[:-1])}, and {objects[-1]}"
    
    def _get_accurate_fallback(self, song_name, genre, instruments, tempo, 
                             image_mood, color_tone, caption):
        """Generate accurate fallback explanation without assumptions"""
        
        templates = [
            f"We selected '{song_name}' because its {genre} style complements the {image_mood} atmosphere of your {color_tone}-toned image. "
            f"The {instruments} and {tempo} BPM tempo create a harmonious match. "
            f"Your caption '{caption}' adds the perfect personal touch.",
            
            f"Your image's {color_tone} color palette and {image_mood} mood pair well with '{song_name}'. "
            f"The {genre} arrangement featuring {instruments} creates a cohesive audio-visual experience. "
            f"Your caption '{caption}' beautifully expresses this connection.",
            
            f"The combination of your image's {image_mood} atmosphere and {color_tone} tones inspired us to choose '{song_name}'. "
            f"This {genre} track with its {instruments} and {tempo} BPM tempo enhances the overall mood. "
            f"Your caption '{caption}' completes the narrative perfectly."
        ]
        
        return random.choice(templates)
    
    # Remove the old template-based methods to prevent accidental use
    def _get_explanation_templates(self):
        """DEPRECATED - Old template system that caused repetitive explanations"""
        return {}
    
    def _get_generic_explanation(self, image_analysis, song, caption):
        """DEPRECATED - Old generic explanation method"""
        return self._get_accurate_fallback(
            song.get('name', 'this track'),
            song.get('genre', 'unique'),
            song.get('instruments', 'melodic elements'),
            song.get('tempo', 'balanced'),
            image_analysis.get('mood', 'captivating'),
            image_analysis.get('color_tone', 'harmonious'),
            caption
        )