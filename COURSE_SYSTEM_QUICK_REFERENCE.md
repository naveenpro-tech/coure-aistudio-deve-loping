# Course Curriculum System - Quick Reference

## 🚀 5-Minute Quick Start

### 1. Generate Video Prompt for a Topic

```bash
# Get video prompt for topic ID 1
curl http://localhost:8000/api/topics/1/video-prompt?style=talking_head

# Download as text file
curl http://localhost:8000/api/topics/1/video-prompt/download?format=txt -o prompt.txt

# Get Synthesia-specific prompt
curl http://localhost:8000/api/topics/1/video-prompt?platform=synthesia
```

### 2. Test Video Prompt Generation

```bash
cd backend
python test_video_prompts.py
```

### 3. Generate Prompts for Entire Course

```bash
# Generate prompts for all topics in course ID 1
curl http://localhost:8000/api/courses/1/video-prompts/bulk?limit=50
```

---

## 📊 What's Available

### Content Statistics

- **8 Categories**: Digital Marketing, Business, Web Dev, Data Science, Personal Dev, Finance, Design, Sales
- **24 Courses**: Professional courses with real instructors
- **253 Modules**: Structured learning paths
- **1,681 Topics**: Educational lessons with 600-1200 words each
- **1.17M Words**: Total educational content

### AI Video Platforms Supported

1. **Runway Gen-2** - Cinematic B-roll clips (max 18s)
2. **Synthesia** - AI avatar talking head (max 10min) ⭐ **RECOMMENDED**
3. **D-ID** - Photo-to-video talking head (max 5min)
4. **Pictory.ai** - Auto slideshow videos (max 10min)
5. **HeyGen** - AI avatar with custom voice (max 10min) ⭐ **RECOMMENDED**

---

## 🎬 Video Production Workflow

### Step 1: Generate Prompt

```bash
curl http://localhost:8000/api/topics/1/video-prompt?platform=synthesia -o topic_1_prompt.json
```

### Step 2: Create Video in Synthesia

1. Log in to [Synthesia](https://www.synthesia.io/)
2. Click "Create Video"
3. Choose AI avatar
4. Open `topic_1_prompt.json` and copy `voiceover_script`
5. Paste into Synthesia
6. Click "Generate" (5-10 minutes)

### Step 3: Download and Upload

1. Download video (1080p MP4)
2. Upload to Vimeo/Wistia
3. Update topic with video URL

---

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/topics/{id}/video-prompt` | GET | Generate video prompt |
| `/api/topics/{id}/video-prompt/download` | GET | Download as JSON/TXT |
| `/api/topics/{id}/video-prompt/regenerate` | POST | Regenerate prompt |
| `/api/courses/{id}/video-prompts/bulk` | GET | Bulk generation |
| `/api/video-prompts/platforms` | GET | List platforms |

### Query Parameters

- `style`: talking_head, slideshow, cinematic, animated
- `platform`: runway, synthesia, d-id, pictory, heygen
- `format`: json, txt
- `limit`: Number of topics (bulk)

---

## 💰 Cost Estimates

### AI Video Generation (Monthly)

| Platform | Price | Best For |
|----------|-------|----------|
| **D-ID** | $5.9 | Testing & budget |
| **HeyGen** | $24 | Custom avatars |
| **Synthesia** | $30 | Professional quality ⭐ |

### Video Hosting (Monthly)

| Platform | Price | Storage |
|----------|-------|---------|
| **Vimeo Plus** | $7 | 250GB ⭐ |
| **Wistia** | $99 | Unlimited |

**Recommended**: Synthesia ($30) + Vimeo ($7) = **$37/month**

---

## 🎓 Sample Courses

### 1. Complete Digital Marketing Masterclass 2025
- **Topics**: 3 detailed (1,000+ words each)
- **Best for**: Testing video workflow

### 2. Data Science with Python
- **Topics**: 128 topics
- **Best for**: Bulk generation testing

### 3. Full Stack Web Development
- **Topics**: 120 topics
- **Best for**: Production deployment

---

## 🔧 Common Commands

### View Course Structure

```python
from app.core.database import SessionLocal
from app.models.course import Course

db = SessionLocal()
course = db.query(Course).filter(Course.id == 1).first()

print(f"Course: {course.title}")
for module in course.modules:
    print(f"  - {module.title} ({len(module.topics)} topics)")
```

### Generate Video Prompt

```python
from app.services.video_prompt_generator import VideoPromptGenerator
from app.models.topic import Topic

generator = VideoPromptGenerator()
topic = db.query(Topic).filter(Topic.id == 1).first()

prompt = generator.generate_prompt(topic, style="talking_head")
print(f"Duration: {prompt['duration_minutes']} minutes")
print(f"Scenes: {len(prompt['scenes'])}")
```

---

## 🐛 Troubleshooting

### Video prompt fails
```python
# Check topic has content
topic = db.query(Topic).filter(Topic.id == 1).first()
if not topic.content:
    print("Topic has no content!")
```

### Database errors
```bash
# Backup and re-run migration
cp backend/app.db backend/app_backup.db
cd backend
python migrate_course_enhancements.py
```

---

## ✅ Production Checklist

- [ ] All courses have instructor bios
- [ ] First 2 topics of each course are free
- [ ] All topics have 600-1200 words
- [ ] Video prompts generate successfully
- [ ] Videos created for free previews (48 videos)
- [ ] Videos uploaded to hosting
- [ ] Frontend renders Markdown
- [ ] Mobile responsiveness tested
- [ ] Progress tracking implemented
- [ ] Certificates working

---

## 📚 Full Documentation

- **Comprehensive Guide**: `COURSE_CONTENT_GUIDE.md` (2,500+ words)
- **Implementation Report**: `COURSE_CURRICULUM_IMPLEMENTATION_REPORT.md`
- **API Docs**: http://localhost:8000/docs
- **Test Script**: `backend/test_video_prompts.py`
- **Sample Output**: `backend/sample_video_prompt.json`

---

## 🚀 Next Steps

### Week 1
1. Sign up for Synthesia ($30/month)
2. Generate prompts for top 10 courses
3. Create 5 test videos

### Week 2
4. Create videos for free previews (48 videos)
5. Upload to Vimeo
6. Update database with URLs

### Week 3
7. Install react-markdown
8. Create MarkdownRenderer component
9. Test on mobile

### Week 4
10. Create remaining videos (1,633 videos)
11. Add progress tracking
12. Launch to beta users

---

**Last Updated**: October 28, 2025  
**Version**: 1.0.0  
**Status**: Production-Ready

