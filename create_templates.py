#!/usr/bin/env python3
import os

# Create template directories
os.makedirs('app/templates/auth', exist_ok=True)
os.makedirs('app/templates/dashboard', exist_ok=True)
os.makedirs('app/templates/partials', exist_ok=True)
os.makedirs('app/templates/errors', exist_ok=True)

print("Creating Flask templates...")
print("✓ Created template directories")
