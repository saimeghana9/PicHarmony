from utils.drive_client import GoogleDriveClient
import pandas as pd

def debug_specific_files():
    drive_client = GoogleDriveClient()
    
    # Read the CSV to get all filenames
    df = pd.read_csv('music_features.csv')
    all_filenames = df['filename'].tolist()
    
    print(f"📋 Testing all {len(all_filenames)} files from CSV...")
    
    found_count = 0
    missing_files = []
    
    for i, filename in enumerate(all_filenames):
        print(f"\n[{i+1}/{len(all_filenames)}] Testing: {filename}")
        file_id = drive_client.find_music_file(filename)
        
        if file_id:
            found_count += 1
            print(f"✅ FOUND: {filename}")
        else:
            missing_files.append(filename)
            print(f"❌ MISSING: {filename}")
    
    print(f"\n📊 SUMMARY:")
    print(f"✅ Found: {found_count}/{len(all_filenames)} files")
    print(f"❌ Missing: {len(missing_files)} files")
    
    if missing_files:
        print(f"\n🔍 Missing files:")
        for missing in missing_files[:10]:  # Show first 10 missing
            print(f"   - {missing}")
        if len(missing_files) > 10:
            print(f"   ... and {len(missing_files) - 10} more")
    
    return found_count, missing_files

if __name__ == "__main__":
    found, missing = debug_specific_files()