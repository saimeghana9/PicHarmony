import numpy as np
from PIL import Image
import colorsys
from collections import Counter

class ImageAnalyzer:
    def analyze_image(self, image_path):
        """Comprehensive image analysis with accurate mood detection and object validation"""
        try:
            image = Image.open(image_path)
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
                
            img_array = np.array(image)
            
            # Comprehensive analysis
            brightness = self._calculate_brightness(img_array)
            color_palette = self._analyze_color_palette(img_array)
            contrast = self._calculate_contrast(img_array)
            saturation = self._calculate_saturation(img_array)
            
            # Determine mood based on multiple factors
            mood, energy_level, color_tone = self._determine_mood_comprehensive(
                brightness, color_palette, contrast, saturation
            )
            
            # Object detection placeholder - ONLY include if you have actual detection
            detected_objects = []  # Empty until you implement real object detection
            
            return {
                'mood': mood,
                'energy_level': energy_level,
                'brightness': brightness,
                'color_tone': color_tone,
                'color_palette': color_palette,
                'contrast': contrast,
                'saturation': saturation,
                'detected_objects': detected_objects,  # EMPTY - no false objects!
                'analysis_confidence': self._calculate_confidence(brightness, contrast, saturation)
            }
            
        except Exception as e:
            print(f"❌ Image analysis error: {e}")
            return self._get_default_analysis()
    
    def _calculate_brightness(self, img_array):
        """Calculate accurate brightness using luminance formula"""
        # Convert to luminance (human perception)
        r, g, b = img_array[:,:,0], img_array[:,:,1], img_array[:,:,2]
        luminance = 0.299 * r + 0.587 * g + 0.114 * b
        return np.mean(luminance) / 255.0
    
    def _analyze_color_palette(self, img_array, num_colors=5):
        """Analyze dominant colors in the image"""
        # Resize for performance
        small_img = img_array[::10, ::10]  # Sample every 10th pixel
        
        # Convert to HSV for better color analysis
        hsv_pixels = []
        for pixel in small_img.reshape(-1, 3):
            r, g, b = pixel[0]/255.0, pixel[1]/255.0, pixel[2]/255.0
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            hsv_pixels.append((h, s, v))
        
        hsv_pixels = np.array(hsv_pixels)
        
        # Analyze color distribution
        avg_saturation = np.mean(hsv_pixels[:,1])
        avg_value = np.mean(hsv_pixels[:,2])
        
        # Determine dominant color family
        hue_bins = {
            'red': (0.0, 0.1), 'orange': (0.1, 0.2), 'yellow': (0.2, 0.3),
            'green': (0.3, 0.5), 'blue': (0.5, 0.7), 'purple': (0.7, 0.9),
            'pink': (0.9, 1.0)
        }
        
        color_counts = {}
        for hue in hsv_pixels[:,0]:
            for color_name, (low, high) in hue_bins.items():
                if low <= hue < high:
                    color_counts[color_name] = color_counts.get(color_name, 0) + 1
                    break
        
        if color_counts:
            dominant_color = max(color_counts.items(), key=lambda x: x[1])[0]
        else:
            dominant_color = 'balanced'
        
        return {
            'dominant_color': dominant_color,
            'saturation_level': avg_saturation,
            'value_level': avg_value,
            'color_variety': len(color_counts)
        }
    
    def _calculate_contrast(self, img_array):
        """Calculate image contrast"""
        gray = np.mean(img_array, axis=2)
        return np.std(gray) / 255.0
    
    def _calculate_saturation(self, img_array):
        """Calculate average saturation"""
        hsv_img = np.array(Image.fromarray(img_array).convert('HSV'))
        return np.mean(hsv_img[:,:,1]) / 255.0
    
    def _determine_mood_comprehensive(self, brightness, color_palette, contrast, saturation):
        """Determine mood based on multiple image characteristics"""
        dominant_color = color_palette['dominant_color']
        saturation_level = color_palette['saturation_level']
        color_variety = color_palette['color_variety']
        
        # Mood scoring system
        mood_score = 0
        energy_score = 0
        
        # Brightness influence
        if brightness > 0.7:
            mood_score += 2
            energy_score += 1
        elif brightness < 0.3:
            mood_score -= 2
            energy_score -= 1
        
        # Color influence
        color_mood_weights = {
            'red': 1, 'orange': 2, 'yellow': 2,  # Warm colors = happy
            'green': 0, 'blue': -1, 'purple': -1, 'pink': 1  # Cool colors = calm/mysterious
        }
        mood_score += color_mood_weights.get(dominant_color, 0)
        
        # Saturation influence
        if saturation_level > 0.6:
            mood_score += 1
            energy_score += 1
        elif saturation_level < 0.3:
            mood_score -= 1
            energy_score -= 1
        
        # Contrast influence
        if contrast > 0.4:
            energy_score += 1
        
        # Determine final mood
        if mood_score >= 3:
            mood = 'happy'
            energy_level = 'high'
        elif mood_score >= 1:
            mood = 'happy'
            energy_level = 'medium'
        elif mood_score <= -3:
            mood = 'mysterious'
            energy_level = 'low'
        elif mood_score <= -1:
            mood = 'calm'
            energy_level = 'low'
        else:
            # Neutral - determine by brightness
            if brightness > 0.6:
                mood = 'balanced'
                energy_level = 'medium'
            elif brightness < 0.4:
                mood = 'calm'
                energy_level = 'low'
            else:
                mood = 'balanced'
                energy_level = 'medium'
        
        # Color tone based on actual dominant color
        color_tone = dominant_color
        
        return mood, energy_level, color_tone
    
    def _calculate_confidence(self, brightness, contrast, saturation):
        """Calculate confidence in analysis"""
        # Higher contrast and normal brightness = more confident
        confidence = (contrast + (1 - abs(brightness - 0.5)) + saturation) / 3
        return min(confidence, 1.0)
    
    def _get_default_analysis(self):
        """Return default analysis when image processing fails"""
        return {
            'mood': 'neutral',
            'energy_level': 'medium',
            'brightness': 0.5,
            'color_tone': 'balanced',
            'color_palette': {'dominant_color': 'balanced', 'saturation_level': 0.5, 'value_level': 0.5, 'color_variety': 1},
            'contrast': 0.3,
            'saturation': 0.5,
            'detected_objects': [],  # EMPTY - no false objects!
            'analysis_confidence': 0.5
        }