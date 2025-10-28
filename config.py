import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    DRIVE_CREDENTIALS_FILE = 'drive-credentials.json'
    MUSIC_DATA_FILE = 'music_features.csv'
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Google Drive API settings
    SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
    
    # Add these new configurations
    DEBUG = True
    TEMPLATES_AUTO_RELOAD = True