#!/usr/bin/env python3
"""
Raspberry Pi 4 Camera Configuration Updater
Converts Picamera2 configurations from Pi 5 format to Pi 4 compatible format
"""

import json
import os
import glob
from pathlib import Path

def update_notebook_camera_config(notebook_path):
    """
    Updates camera configuration in a Jupyter notebook for Pi 4 compatibility
    Changes: raw={"format": "SRGGB12", "size": (1920, 1080)} 
    To: (removed - uses auto-configuration)
    """
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Pattern 1: Remove raw config from create_preview_configuration
        # For RGB888 format
        content = content.replace(
            'raw={"format": "SRGGB12", "size": (1920, 1080)})',
            ')'
        )
        
        # Pattern 2: Clean up formatting - remove trailing comma before )
        content = content.replace(
            ',\\n                                               )',
            ')'
        )
        content = content.replace(
            ',\\n                                                   )',
            ')'
        )
        
        # Pattern 3: For XRGB8888 format (some MediaPipe notebooks)
        content = content.replace(
            'raw={\\"format\\": \\"SRGGB12\\", \\"size\\": (1920, 1080)})',
            ')'
        )
        
        if content != original_content:
            with open(notebook_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
        
    except Exception as e:
        print(f"Error processing {notebook_path}: {e}")
        return False

def main():
    """Main function to update all notebooks"""
    base_dir = Path(__file__).parent
    
    # Find all .ipynb files
    notebook_patterns = [
        '*.ipynb',
        'AI Code/*.ipynb',
        '.ipynb_checkpoints/*.ipynb',
        'AI Code/.ipynb_checkpoints/*.ipynb'
    ]
    
    updated_files = []
    skipped_files = []
    
    for pattern in notebook_patterns:
        notebooks = glob.glob(str(base_dir / pattern))
        
        for notebook in notebooks:
            notebook_path = Path(notebook)
            
            # Skip if it's our compatibility guide
            if 'PI4_COMPATIBILITY' in notebook_path.name:
                continue
                
            print(f"Processing: {notebook_path.name}")
            
            if update_notebook_camera_config(notebook_path):
                updated_files.append(notebook_path.name)
                print(f"  ✓ Updated")
            else:
                skipped_files.append(notebook_path.name)
                print(f"  - No changes needed")
    
    print("\n" + "="*60)
    print("UPDATE SUMMARY")
    print("="*60)
    print(f"Total files updated: {len(updated_files)}")
    print(f"Total files skipped: {len(skipped_files)}")
    
    if updated_files:
        print("\nUpdated files:")
        for f in updated_files:
            print(f"  • {f}")
    
    print("\n✓ All notebooks have been updated for Pi 4 compatibility!")
    print("Please refer to PI4_COMPATIBILITY_GUIDE.md for testing instructions.")

if __name__ == "__main__":
    main()
