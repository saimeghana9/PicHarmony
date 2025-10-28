# check_files.py
import os

print("📁 Current directory files:")
for file in os.listdir('.'):
    if file.endswith('.json') or file.endswith('.py'):
        print(f"   - {file}")

print("\n🔍 Looking for credentials files...")
cred_files = [f for f in os.listdir('.') if 'credential' in f.lower() or 'client' in f.lower() or 'service' in f.lower()]
if cred_files:
    print("✅ Found potential credentials files:")
    for file in cred_files:
        print(f"   - {file}")
else:
    print("❌ No credentials files found")