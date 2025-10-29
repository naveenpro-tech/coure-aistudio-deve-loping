#!/usr/bin/env python3
"""
Test video prompt generation
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.topic import Topic
from app.services.video_prompt_generator import VideoPromptGenerator
import json

def test_video_prompt_generation():
    """Test generating video prompts for topics"""
    db = SessionLocal()
    generator = VideoPromptGenerator()
    
    try:
        # Get first topic with content
        topic = db.query(Topic).filter(Topic.content.isnot(None)).first()
        
        if not topic:
            print("❌ No topics with content found")
            return
        
        print(f"\n{'='*80}")
        print(f"Testing Video Prompt Generation")
        print(f"{'='*80}\n")
        
        print(f"Topic: {topic.title}")
        print(f"Content length: {len(topic.content)} characters\n")
        
        # Test 1: Generate generic prompt
        print("Test 1: Generic Prompt (talking_head style)")
        print("-" * 80)
        prompt = generator.generate_prompt(topic, style="talking_head")
        print(f"✅ Generated prompt with {len(prompt['scenes'])} scenes")
        print(f"   Duration: {prompt['duration_minutes']} minutes")
        print(f"   Word count: {prompt['estimated_word_count']} words")
        print(f"   First scene: {prompt['scenes'][0]['title']}")
        print()
        
        # Test 2: Generate platform-specific prompts
        print("Test 2: Platform-Specific Prompts")
        print("-" * 80)
        platform_prompts = generator.generate_platform_specific_prompts(topic)
        for platform_key, platform_prompt in platform_prompts.items():
            print(f"✅ {platform_prompt['platform']}: {platform_prompt['duration_minutes']} min")
        print()
        
        # Test 3: Show sample voiceover script
        print("Test 3: Sample Voiceover Script (first 500 chars)")
        print("-" * 80)
        script = prompt['voiceover_script'][:500]
        print(script)
        print("...")
        print()
        
        # Test 4: Show scene breakdown
        print("Test 4: Scene Breakdown")
        print("-" * 80)
        for i, scene in enumerate(prompt['scenes'][:3], 1):  # First 3 scenes
            print(f"\nScene {scene['scene_number']}: {scene['title']}")
            print(f"  Time: {scene['start_time']}s - {scene['end_time']}s")
            print(f"  Visual: {scene['visual_suggestion']}")
            print(f"  Script preview: {scene['script'][:100]}...")
        print()
        
        # Test 5: Test different styles
        print("Test 5: Different Styles")
        print("-" * 80)
        for style in ["talking_head", "slideshow", "cinematic", "animated"]:
            style_prompt = generator.generate_prompt(topic, style=style)
            print(f"✅ {style}: {len(style_prompt['visual_descriptions'])} visual descriptions")
        print()
        
        print(f"{'='*80}")
        print("✅ All tests passed!")
        print(f"{'='*80}\n")
        
        # Save sample output to file
        with open("sample_video_prompt.json", "w") as f:
            json.dump(prompt, f, indent=2)
        print("📄 Sample prompt saved to: sample_video_prompt.json\n")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_video_prompt_generation()

