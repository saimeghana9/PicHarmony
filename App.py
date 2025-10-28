from flask import Flask, request, send_file, jsonify, render_template
import os
import io
import base64
import time
from PIL import Image
import hashlib

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Cache for faster loading
analysis_cache = {}

def get_cache_key(image_data, num_recommendations):
    return hashlib.md5(f"{image_data}_{num_recommendations}".encode()).hexdigest()

# Initialize components
print("\n🔧 Initializing PicHarmony (Free Version)...")

# Try to initialize Google Drive (optional)
drive_client = None
music_recommender = None

try:
    from utils.drive_client import GoogleDriveClient
    from utils.music_recommender import MusicRecommender
    
    if os.path.exists(Config.DRIVE_CREDENTIALS_FILE):
        drive_client = GoogleDriveClient()
        if drive_client.test_connection():
            print("✅ Google Drive: Connected")
            drive_client.list_audio_files()
            music_recommender = MusicRecommender(drive_client)
            print("✅ Music Recommender: Ready")
        else:
            print("⚠️ Google Drive: Connection failed")
    else:
        print("⚠️ Google Drive: No credentials file")
        
except Exception as e:
    print(f"⚠️ Google Drive setup failed: {e}")
    print("💡 App will work without audio playback")

# Initialize other components
try:
    from utils.image_analyzer import ImageAnalyzer
    image_analyzer = ImageAnalyzer()
    print("✅ Image Analyzer: Ready")
except Exception as e:
    print(f"❌ Image Analyzer: {e}")
    image_analyzer = None

try:
    from utils.caption_generator import CaptionGenerator
    caption_generator = CaptionGenerator()
    print("✅ Caption Generator: Ready")
except Exception as e:
    print(f"❌ Caption Generator: {e}")
    caption_generator = None

try:
    from utils.explanation_generator import ExplanationGenerator
    explanation_generator = ExplanationGenerator()
    print("✅ Explanation Generator: Ready")
except Exception as e:
    print(f"❌ Explanation Generator: {e}")
    explanation_generator = None

# Sample music for fallback
SAMPLE_MUSIC = [
    {
        'name': 'Calming Piano',
        'artist': 'Nature Sounds',
        'genre': 'Ambient',
        'drive_id': None,
        'caption': 'Soft piano melodies perfect for your serene image.',
        'explanation': 'The gentle piano tones complement the calm atmosphere.'
    },
    {
        'name': 'Uplifting Strings', 
        'artist': 'Orchestra',
        'genre': 'Classical',
        'drive_id': None,
        'caption': 'Majestic strings that elevate your image moment.',
        'explanation': 'The orchestral arrangement matches the emotional depth.'
    }
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    start_time = time.time()
    
    if 'image' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    num_recommendations = int(request.form.get('num_recommendations', 3))
    image_path = None
    
    try:
        # Check cache
        file_data = file.read()
        cache_key = get_cache_key(file_data, num_recommendations)
        file.seek(0)
        
        if cache_key in analysis_cache:
            print("⚡ Serving from cache")
            cached_result = analysis_cache[cache_key]
            return render_template('results.html', **cached_result, load_time=0.5)
        
        # Save uploaded image
        image_path = f"temp_{int(time.time())}_{file.filename}"
        file.save(image_path)
        
        # Analyze image
        print("🖼️ Analyzing image...")
        image_analysis = image_analyzer.analyze_image(image_path) if image_analyzer else {
            'mood': 'neutral', 'color_tone': 'balanced', 'description': 'Analysis unavailable'
        }
        print(f"✅ Image mood: {image_analysis.get('mood', 'unknown')}")
        
        # Get recommendations
        print("🎵 Finding music matches...")
        raw_recommendations = music_recommender.get_recommendations(image_analysis, num_recommendations) if music_recommender else []
        
        # Fallback to sample music
        if not raw_recommendations:
            print("⚠️ Using sample recommendations")
            raw_recommendations = SAMPLE_MUSIC[:num_recommendations]
        
        # Safe dict conversion for template
        recommendations = []
        for song in raw_recommendations:
            if not song:
                continue
            # Add captions and explanations
            caption = (caption_generator.generate_caption(image_analysis, song)
                       if caption_generator else f"Enjoy {song.get('name', 'music')} 🎵")
            explanation = (explanation_generator.generate_explanation(image_analysis, song, caption)
                           if explanation_generator else f"The {song.get('genre', 'music')} vibes complement your image.")
            
            recommendations.append({
                'name': song.get('name', 'Unknown Track'),
                'filename': song.get('filename', 'unknown.mp3'),
                'drive_id': song.get('drive_id'),
                'match_score': song.get('match_score', 0.0),
                'match_percentage': song.get('match_percentage', 0.0),
                'mood': song.get('mood', 'neutral'),
                'energy': song.get('energy', 0.5),
                'tempo': song.get('tempo', 120),
                'genre': song.get('genre', 'unknown'),
                'instruments': song.get('instruments', ''),
                'caption': caption,
                'explanation': explanation
            })
        
        # Prepare image for template
        try:
            image = Image.open(image_path)
            if image.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])
                image = background
            elif image.mode != 'RGB':
                image = image.convert('RGB')
            image.thumbnail((180, 180))
            buffered = io.BytesIO()
            image.save(buffered, format="JPEG", quality=85)
            img_str = base64.b64encode(buffered.getvalue()).decode()
        except Exception as e:
            print(f"❌ Image processing error: {e}")
            img_str = ""
        
        # Cache results
        analysis_cache[cache_key] = {
            'image_data': img_str,
            'analysis': image_analysis,
            'recommendations': recommendations
        }
        if len(analysis_cache) > 10:
            analysis_cache.pop(next(iter(analysis_cache)))
        
        load_time = round(time.time() - start_time, 2)
        print(f"⏱️ Total time: {load_time}s")
        
        return render_template(
            'results.html',
            image_data=img_str,
            analysis=image_analysis,
            recommendations=recommendations,
            load_time=load_time
        )
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500
    finally:
        if image_path and os.path.exists(image_path):
            try:
                os.remove(image_path)
            except:
                pass

@app.route('/play/<file_id>')
def play_song(file_id):
    """Stream audio if available"""
    print(f"\n🎵 Playing: {file_id}")
    
    if not file_id or file_id in ['None', 'null', '']:
        return jsonify({'error': 'Invalid file ID'}), 400
    
    if not drive_client:
        return jsonify({'error': 'Audio playback not available'}), 503
    
    try:
        audio_stream = drive_client.get_audio_file(file_id)
        if audio_stream:
            file_size = len(audio_stream.getvalue())
            print(f"✅ Audio ready: {file_size} bytes")
            
            response = send_file(
                audio_stream,
                mimetype='audio/mpeg',
                as_attachment=False,
                download_name='music.mp3'
            )
            
            response.headers['Content-Length'] = file_size
            response.headers['Accept-Ranges'] = 'bytes'
            
            return response
        else:
            return jsonify({'error': 'Audio unavailable'}), 404
            
    except Exception as e:
        print(f"❌ Playback error: {e}")
        return jsonify({'error': 'Playback failed'}), 500

@app.route('/status')
def status():
    return jsonify({
        'drive_connected': drive_client is not None,
        'audio_files': len(drive_client.audio_files) if drive_client else 0,
        'cache_size': len(analysis_cache)
    })

if __name__ == '__main__':
    # Get port from environment variable or default to 5000
    port = int(os.environ.get('PORT', 5000))
    # Run in production mode (debug=False)
    app.run(host='0.0.0.0', port=port, debug=False)
