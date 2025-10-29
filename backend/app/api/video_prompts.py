"""
Video Prompts API Endpoints
Generate AI video prompts from course topic content
"""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
import json

from app.core.database import get_db
from app.models.topic import Topic
from app.models.course import Course
from app.models.module import Module
from app.services.video_prompt_generator import VideoPromptGenerator

router = APIRouter(prefix="/api", tags=["video-prompts"])

# Initialize video prompt generator
video_generator = VideoPromptGenerator()


@router.get("/topics/{topic_id}/video-prompt")
async def get_topic_video_prompt(
    topic_id: int,
    style: str = "talking_head",
    platform: Optional[str] = None,
    db: Session = Depends(get_db)
) -> Dict:
    """
    Generate video prompt for a specific topic
    
    Args:
        topic_id: ID of the topic
        style: Video style (talking_head, slideshow, cinematic, animated)
        platform: Optional platform (runway, synthesia, d-id, pictory, heygen)
        
    Returns:
        Video prompt with script, scenes, and visual descriptions
    """
    # Get topic from database
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    if not topic.content:
        raise HTTPException(status_code=400, detail="Topic has no content to generate video prompt")
    
    try:
        if platform:
            # Generate platform-specific prompt
            if platform not in video_generator.PLATFORMS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid platform. Choose from: {', '.join(video_generator.PLATFORMS.keys())}"
                )
            
            all_prompts = video_generator.generate_platform_specific_prompts(topic)
            prompt = all_prompts[platform]
        else:
            # Generate generic prompt
            prompt = video_generator.generate_prompt(topic, style=style)
        
        # Add topic metadata
        module = db.query(Module).filter(Module.id == topic.module_id).first()
        course = db.query(Course).filter(Course.id == module.course_id).first() if module else None
        
        prompt["metadata"] = {
            "topic_id": topic.id,
            "topic_title": topic.title,
            "module_title": module.title if module else None,
            "course_title": course.title if course else None
        }
        
        return prompt
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating video prompt: {str(e)}")


@router.get("/topics/{topic_id}/video-prompt/download")
async def download_topic_video_prompt(
    topic_id: int,
    style: str = "talking_head",
    platform: Optional[str] = None,
    format: str = "json",
    db: Session = Depends(get_db)
):
    """
    Download video prompt as a file
    
    Args:
        topic_id: ID of the topic
        style: Video style
        platform: Optional platform
        format: Output format (json, txt)
        
    Returns:
        File download response
    """
    # Get topic from database
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    try:
        if platform:
            all_prompts = video_generator.generate_platform_specific_prompts(topic)
            prompt = all_prompts[platform]
        else:
            prompt = video_generator.generate_prompt(topic, style=style)
        
        # Generate filename
        safe_title = "".join(c for c in topic.title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')
        
        if format == "json":
            content = json.dumps(prompt, indent=2)
            media_type = "application/json"
            filename = f"{safe_title}_video_prompt.json"
        elif format == "txt":
            # Format as readable text
            content = f"""VIDEO PROMPT FOR: {topic.title}
{'=' * 80}

STYLE: {prompt.get('style', 'N/A')}
DURATION: {prompt.get('duration_minutes', 'N/A')} minutes
PLATFORM: {prompt.get('platform', 'Generic')}

{'=' * 80}
VOICEOVER SCRIPT
{'=' * 80}

{prompt.get('voiceover_script', 'N/A')}

{'=' * 80}
SCENE BREAKDOWN
{'=' * 80}

"""
            for scene in prompt.get('scenes', []):
                content += f"\nScene {scene['scene_number']}: {scene['title']}\n"
                content += f"Time: {scene['start_time']}s - {scene['end_time']}s ({scene['duration']}s)\n"
                content += f"Visual: {scene['visual_suggestion']}\n"
                content += f"Script: {scene['script'][:100]}...\n"
                content += "-" * 80 + "\n"
            
            content += f"\n{'=' * 80}\n"
            content += "VISUAL DESCRIPTIONS\n"
            content += f"{'=' * 80}\n\n"
            for desc in prompt.get('visual_descriptions', []):
                content += f"• {desc}\n"
            
            if 'instructions' in prompt:
                content += f"\n{'=' * 80}\n"
                content += "PLATFORM INSTRUCTIONS\n"
                content += f"{'=' * 80}\n\n"
                content += prompt['instructions']
            
            media_type = "text/plain"
            filename = f"{safe_title}_video_prompt.txt"
        else:
            raise HTTPException(status_code=400, detail="Invalid format. Choose 'json' or 'txt'")
        
        return Response(
            content=content,
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating download: {str(e)}")


@router.post("/topics/{topic_id}/video-prompt/regenerate")
async def regenerate_topic_video_prompt(
    topic_id: int,
    style: str = "talking_head",
    db: Session = Depends(get_db)
) -> Dict:
    """
    Regenerate video prompt for a topic (same as GET but POST for semantic clarity)
    
    Args:
        topic_id: ID of the topic
        style: Video style
        
    Returns:
        Newly generated video prompt
    """
    # This is essentially the same as GET, but POST makes it clear it's regenerating
    return await get_topic_video_prompt(topic_id, style, None, db)


@router.get("/courses/{course_id}/video-prompts/bulk")
async def get_course_video_prompts_bulk(
    course_id: int,
    style: str = "talking_head",
    platform: Optional[str] = None,
    limit: int = 10,
    db: Session = Depends(get_db)
) -> Dict:
    """
    Generate video prompts for all topics in a course (or first N topics)
    
    Args:
        course_id: ID of the course
        style: Video style
        platform: Optional platform
        limit: Maximum number of topics to process (default 10)
        
    Returns:
        Dictionary with course info and list of video prompts
    """
    # Get course from database
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    
    # Get all modules for this course
    modules = db.query(Module).filter(Module.course_id == course_id).order_by(Module.display_order).all()
    
    # Get all topics from these modules
    all_topics = []
    for module in modules:
        topics = db.query(Topic).filter(
            Topic.module_id == module.id,
            Topic.content.isnot(None)  # Only topics with content
        ).order_by(Topic.display_order).all()
        all_topics.extend(topics)
    
    # Limit number of topics
    topics_to_process = all_topics[:limit]
    
    if not topics_to_process:
        raise HTTPException(status_code=404, detail="No topics with content found in this course")
    
    # Generate prompts for each topic
    prompts = []
    for topic in topics_to_process:
        try:
            if platform:
                all_platform_prompts = video_generator.generate_platform_specific_prompts(topic)
                prompt = all_platform_prompts[platform]
            else:
                prompt = video_generator.generate_prompt(topic, style=style)
            
            # Add topic metadata
            module = db.query(Module).filter(Module.id == topic.module_id).first()
            prompt["metadata"] = {
                "topic_id": topic.id,
                "topic_title": topic.title,
                "module_title": module.title if module else None,
                "module_id": module.id if module else None
            }
            
            prompts.append(prompt)
        except Exception as e:
            # Log error but continue processing other topics
            prompts.append({
                "topic_id": topic.id,
                "topic_title": topic.title,
                "error": str(e)
            })
    
    return {
        "course_id": course.id,
        "course_title": course.title,
        "total_topics_in_course": len(all_topics),
        "topics_processed": len(topics_to_process),
        "style": style,
        "platform": platform,
        "prompts": prompts
    }


@router.get("/video-prompts/platforms")
async def get_supported_platforms() -> Dict:
    """
    Get list of supported AI video platforms and their capabilities
    
    Returns:
        Dictionary of supported platforms with details
    """
    return {
        "platforms": video_generator.PLATFORMS,
        "styles": ["talking_head", "slideshow", "cinematic", "animated"],
        "default_style": "talking_head"
    }

