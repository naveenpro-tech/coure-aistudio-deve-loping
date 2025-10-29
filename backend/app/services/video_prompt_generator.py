"""
Video Prompt Generator Service
Generates AI video prompts from course topic content for various platforms
"""

import re
from typing import Dict, List, Optional
from app.models.topic import Topic


class VideoPromptGenerator:
    """
    Generate video prompts for AI video generation platforms
    Supports: Runway Gen-2, Synthesia, D-ID, Pictory.ai, HeyGen
    """
    
    # Platform-specific configurations
    PLATFORMS = {
        "runway": {
            "name": "Runway Gen-2",
            "max_duration": 18,  # seconds
            "style": "cinematic",
            "supports_voiceover": False
        },
        "synthesia": {
            "name": "Synthesia",
            "max_duration": 600,  # 10 minutes
            "style": "talking_head",
            "supports_voiceover": True
        },
        "d-id": {
            "name": "D-ID",
            "max_duration": 300,  # 5 minutes
            "style": "talking_head",
            "supports_voiceover": True
        },
        "pictory": {
            "name": "Pictory.ai",
            "max_duration": 600,  # 10 minutes
            "style": "slideshow",
            "supports_voiceover": True
        },
        "heygen": {
            "name": "HeyGen",
            "max_duration": 600,  # 10 minutes
            "style": "talking_head",
            "supports_voiceover": True
        }
    }
    
    def __init__(self):
        pass
    
    def generate_prompt(self, topic: Topic, style: str = "talking_head") -> Dict:
        """
        Generate a comprehensive video prompt for a topic
        
        Args:
            topic: Topic model instance with content
            style: Video style (talking_head, slideshow, cinematic, animated)
        
        Returns:
            Dictionary with voiceover script, scene breakdown, and visual descriptions
        """
        if not topic.content:
            raise ValueError("Topic must have content to generate video prompt")
        
        # Extract key information from topic content
        title = topic.title
        content = topic.content
        duration_seconds = topic.duration if topic.duration else 600  # Default 10 minutes
        duration_minutes = duration_seconds // 60
        
        # Generate voiceover script
        voiceover_script = self.generate_voiceover_script(content, duration_minutes)
        
        # Create scene breakdown
        scenes = self.create_scene_breakdown(voiceover_script, duration_minutes)
        
        # Generate visual descriptions
        visual_descriptions = self._generate_visual_descriptions(content, style)
        
        return {
            "topic_id": topic.id,
            "topic_title": title,
            "style": style,
            "duration_minutes": duration_minutes,
            "voiceover_script": voiceover_script,
            "scenes": scenes,
            "visual_descriptions": visual_descriptions,
            "estimated_word_count": len(voiceover_script.split())
        }
    
    def generate_voiceover_script(self, content: str, duration_minutes: int) -> str:
        """
        Generate a voiceover script from Markdown content
        
        Args:
            content: Markdown content from topic
            duration_minutes: Target duration in minutes
        
        Returns:
            Formatted voiceover script
        """
        # Remove Markdown formatting
        text = self._strip_markdown(content)
        
        # Calculate target word count (150 words per minute for comfortable pace)
        target_words = duration_minutes * 150
        
        # Extract key sections
        sections = self._extract_sections(content)
        
        # Build script
        script_parts = []
        
        # Introduction
        if "Introduction" in sections:
            intro = self._summarize_text(sections["Introduction"], max_words=100)
            script_parts.append(f"[INTRODUCTION]\n{intro}\n")
        
        # Main content
        main_sections = [k for k in sections.keys() if k not in ["Introduction", "Key Takeaways", "Action Items", "Additional Resources"]]
        for section_name in main_sections:
            section_text = self._summarize_text(sections[section_name], max_words=200)
            script_parts.append(f"[{section_name.upper()}]\n{section_text}\n")
        
        # Key takeaways
        if "Key Takeaways" in sections:
            takeaways = self._summarize_text(sections["Key Takeaways"], max_words=100)
            script_parts.append(f"[KEY TAKEAWAYS]\n{takeaways}\n")
        
        # Conclusion
        script_parts.append("[CONCLUSION]\nThank you for watching. Apply what you've learned today, and I'll see you in the next lesson.\n")
        
        script = "\n".join(script_parts)
        
        # Adjust to target word count
        current_words = len(script.split())
        if current_words > target_words * 1.2:  # More than 20% over
            script = self._trim_script(script, target_words)
        
        return script
    
    def create_scene_breakdown(self, script: str, duration_minutes: int) -> List[Dict]:
        """
        Break script into scenes with timing and visual suggestions
        
        Args:
            script: Voiceover script
            duration_minutes: Total duration in minutes
        
        Returns:
            List of scene dictionaries
        """
        # Split script into sections
        sections = re.split(r'\[([A-Z\s]+)\]', script)
        scenes = []
        
        total_duration = duration_minutes * 60  # Convert to seconds
        section_count = len([s for s in sections if s.strip() and not s.isupper()])
        avg_scene_duration = total_duration / max(section_count, 1)
        
        current_time = 0
        scene_number = 1
        
        for i in range(1, len(sections), 2):
            if i + 1 >= len(sections):
                break
            
            section_name = sections[i].strip()
            section_text = sections[i + 1].strip()
            
            if not section_text:
                continue
            
            # Calculate scene duration based on word count
            word_count = len(section_text.split())
            scene_duration = (word_count / 150) * 60  # 150 words per minute
            
            # Generate visual suggestion based on section
            visual_suggestion = self._get_visual_suggestion(section_name, section_text)
            
            scenes.append({
                "scene_number": scene_number,
                "title": section_name,
                "start_time": round(current_time, 1),
                "end_time": round(current_time + scene_duration, 1),
                "duration": round(scene_duration, 1),
                "script": section_text,
                "visual_suggestion": visual_suggestion,
                "word_count": word_count
            })
            
            current_time += scene_duration
            scene_number += 1
        
        return scenes
    
    def generate_platform_specific_prompts(self, topic: Topic) -> Dict[str, Dict]:
        """
        Generate prompts optimized for each AI video platform
        
        Args:
            topic: Topic model instance
        
        Returns:
            Dictionary with platform-specific prompts
        """
        base_prompt = self.generate_prompt(topic)
        platform_prompts = {}
        
        for platform_key, platform_config in self.PLATFORMS.items():
            platform_prompts[platform_key] = self._adapt_for_platform(
                base_prompt,
                platform_key,
                platform_config
            )
        
        return platform_prompts
    
    # Private helper methods
    
    def _strip_markdown(self, text: str) -> str:
        """Remove Markdown formatting from text"""
        # Remove headers
        text = re.sub(r'#{1,6}\s+', '', text)
        # Remove bold/italic
        text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)
        text = re.sub(r'\*([^*]+)\*', r'\1', text)
        # Remove links
        text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
        # Remove code blocks
        text = re.sub(r'```[^`]+```', '', text)
        # Remove inline code
        text = re.sub(r'`([^`]+)`', r'\1', text)
        # Remove bullet points
        text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)
        # Remove numbered lists
        text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
        
        return text.strip()
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from Markdown content"""
        sections = {}
        current_section = "Introduction"
        current_content = []
        
        lines = content.split('\n')
        for line in lines:
            # Check if line is a header
            header_match = re.match(r'^#{1,3}\s+(.+)$', line)
            if header_match:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                # Start new section
                current_section = header_match.group(1)
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections
    
    def _summarize_text(self, text: str, max_words: int) -> str:
        """Summarize text to fit within word limit"""
        words = text.split()
        if len(words) <= max_words:
            return text
        
        # Take first max_words and try to end at sentence boundary
        truncated = ' '.join(words[:max_words])
        last_period = truncated.rfind('.')
        if last_period > max_words * 0.8:  # If we can end at a sentence within 80% of target
            return truncated[:last_period + 1]
        
        return truncated + '...'
    
    def _trim_script(self, script: str, target_words: int) -> str:
        """Trim script to target word count while preserving structure"""
        # This is a simplified version - in production, use more sophisticated summarization
        words = script.split()
        if len(words) <= target_words:
            return script
        
        return ' '.join(words[:target_words]) + '...'
    
    def _generate_visual_descriptions(self, content: str, style: str) -> List[str]:
        """Generate visual descriptions based on content and style"""
        descriptions = []
        
        if style == "talking_head":
            descriptions.append("Professional instructor in modern office setting")
            descriptions.append("Clean background with subtle branding")
            descriptions.append("Good lighting and eye contact with camera")
        elif style == "slideshow":
            descriptions.append("Title slide with topic name and key visual")
            descriptions.append("Bullet points with icons and graphics")
            descriptions.append("Charts and diagrams for data visualization")
            descriptions.append("Example screenshots or images")
        elif style == "cinematic":
            descriptions.append("B-roll footage related to topic")
            descriptions.append("Dynamic camera movements")
            descriptions.append("Professional color grading")
        elif style == "animated":
            descriptions.append("Animated characters or icons")
            descriptions.append("Motion graphics and transitions")
            descriptions.append("Infographic-style visualizations")
        
        return descriptions
    
    def _get_visual_suggestion(self, section_name: str, section_text: str) -> str:
        """Get visual suggestion for a scene based on content"""
        section_lower = section_name.lower()
        
        if "introduction" in section_lower:
            return "Title card with topic name, then transition to instructor"
        elif "example" in section_lower or "case study" in section_lower:
            return "Screen recording or visual example with annotations"
        elif "takeaway" in section_lower or "summary" in section_lower:
            return "Bullet points appearing one by one with emphasis"
        elif "action" in section_lower or "exercise" in section_lower:
            return "Checklist or step-by-step visual guide"
        else:
            return "Instructor explaining with supporting graphics/text overlay"
    
    def _adapt_for_platform(self, base_prompt: Dict, platform_key: str, platform_config: Dict) -> Dict:
        """Adapt base prompt for specific platform requirements"""
        adapted = base_prompt.copy()
        adapted["platform"] = platform_config["name"]
        adapted["platform_key"] = platform_key
        
        max_duration = platform_config["max_duration"]
        if base_prompt["duration_minutes"] * 60 > max_duration:
            # Trim to fit platform limits
            adapted["duration_minutes"] = max_duration // 60
            adapted["note"] = f"Content trimmed to fit {platform_config['name']} {max_duration}s limit"
        
        # Add platform-specific instructions
        if platform_key == "runway":
            adapted["instructions"] = "Generate short, cinematic B-roll clips. No voiceover support."
        elif platform_key == "synthesia":
            adapted["instructions"] = "Use AI avatar with professional background. Upload voiceover script."
        elif platform_key == "d-id":
            adapted["instructions"] = "Upload presenter image and voiceover script for talking head video."
        elif platform_key == "pictory":
            adapted["instructions"] = "Provide script and let AI select stock footage and images automatically."
        elif platform_key == "heygen":
            adapted["instructions"] = "Choose AI avatar and voice, paste script for automatic video generation."
        
        return adapted

