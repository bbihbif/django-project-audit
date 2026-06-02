from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.utils import timezone

from .models import LearningProfile, LearningSession, Resource, WeeklyGoal


def demo_user():
    user, _ = User.objects.get_or_create(
        username="learning_demo",
        defaults={"email": "learning@example.com", "first_name": "Stephen", "last_name": "Ohanugo"},
    )
    LearningProfile.objects.get_or_create(user=user, defaults={"bio": "Backend-focused Django learner", "xp": 1240, "rank": "Django Explorer"})
    return user


def ensure_demo_data():
    user = demo_user()
    if user.learning_sessions.exists():
        return user
    today = timezone.now()
    sessions = [
        ("Django Authentication", "Django", 95, "hard", 0),
        ("QuerySet Optimization", "Django", 70, "medium", 1),
        ("Async Python Notes", "Python", 55, "medium", 2),
        ("JavaScript DOM Practice", "JavaScript", 45, "easy", 3),
        ("PostgreSQL Indexes", "Databases", 80, "hard", 5),
    ]
    for title, topic, minutes, difficulty, days_ago in sessions:
        LearningSession.objects.create(
            user=user,
            title=title,
            topic=topic,
            duration_minutes=minutes,
            difficulty=difficulty,
            notes=f"Completed focused study on {title}.",
            resource_link="https://docs.djangoproject.com/",
            completed_at=today - timedelta(days=days_ago),
        )
    for title, target, days, done in [
        ("Finish Django authentication module", 6, 4, False),
        ("Build API endpoints for tracker", 5, 6, True),
        ("Review JavaScript form validation", 3, 2, False),
    ]:
        WeeklyGoal.objects.create(user=user, goal_title=title, target_hours=target, deadline=(today + timedelta(days=days)).date(), completed=done)
    for title, url, category in [
        ("Django auth docs", "https://docs.djangoproject.com/en/stable/topics/auth/", Resource.Category.DJANGO),
        ("Python asyncio guide", "https://docs.python.org/3/library/asyncio.html", Resource.Category.PYTHON),
        ("MDN JavaScript", "https://developer.mozilla.org/en-US/docs/Web/JavaScript", Resource.Category.JAVASCRIPT),
    ]:
        Resource.objects.create(user=user, title=title, url=url, category=category)
    return user


def ensure_profile(user):
    LearningProfile.objects.get_or_create(user=user)
    return user


def calculate_streak(user):
    days = set(user.learning_sessions.values_list("completed_at__date", flat=True))
    current = timezone.localdate()
    streak = 0
    while current in days:
        streak += 1
        current -= timedelta(days=1)
    return streak


def dashboard_snapshot(user=None):
    user = ensure_profile(user) if user is not None else ensure_demo_data()
    week_start = timezone.now() - timedelta(days=7)
    sessions = user.learning_sessions.all()
    weekly_minutes = sessions.filter(completed_at__gte=week_start).aggregate(total=Sum("duration_minutes"))["total"] or 0
    total_minutes = sessions.aggregate(total=Sum("duration_minutes"))["total"] or 0
    goals = user.learning_goals.all()
    completed_goals = goals.filter(completed=True).count()
    topic_rows = sessions.values("topic").annotate(minutes=Sum("duration_minutes"), count=Count("id")).order_by("topic")
    profile = user.learning_profile
    progress = min(100, int((total_minutes / 1800) * 100))
    return {
        "user": {"name": user.get_full_name() or user.username, "rank": profile.rank, "xp": profile.xp},
        "metrics": {
            "streak": calculate_streak(user),
            "weeklyHours": round(weekly_minutes / 60, 1),
            "totalHours": round(total_minutes / 60, 1),
            "completedLessons": sessions.count(),
            "completedGoals": completed_goals,
            "progress": progress,
            "averageMinutes": round(total_minutes / max(1, sessions.count())),
        },
        "sessions": [_session_payload(session) for session in sessions[:20]],
        "goals": [_goal_payload(goal) for goal in goals],
        "resources": [_resource_payload(resource) for resource in user.learning_resources.all()],
        "topics": [{"topic": row["topic"], "minutes": row["minutes"], "count": row["count"]} for row in topic_rows],
        "heatmap": [{"day": (timezone.localdate() - timedelta(days=day)).isoformat(), "count": day % 4 + (1 if day in [0, 1, 2, 3, 5] else 0)} for day in range(20)],
    }


def _session_payload(session):
    return {
        "id": session.id,
        "title": session.title,
        "topic": session.topic,
        "durationMinutes": session.duration_minutes,
        "difficulty": session.difficulty,
        "notes": session.notes,
        "resourceLink": session.resource_link,
        "completedAt": timezone.localtime(session.completed_at).strftime("%Y-%m-%d %H:%M"),
    }


def _goal_payload(goal):
    return {
        "id": goal.id,
        "title": goal.goal_title,
        "targetHours": goal.target_hours,
        "deadline": goal.deadline.isoformat(),
        "completed": goal.completed,
    }


def _resource_payload(resource):
    return {
        "id": resource.id,
        "title": resource.title,
        "url": resource.url,
        "category": resource.category,
    }


def create_session(data, user=None):
    user = ensure_profile(user) if user is not None else ensure_demo_data()
    title = (data.get("title") or "").strip()
    topic = (data.get("topic") or "").strip()
    minutes = int(data.get("durationMinutes") or data.get("duration_minutes") or 0)
    if not title or not topic or minutes <= 0:
        raise ValueError("Title, topic, and duration are required.")
    session = LearningSession.objects.create(
        user=user,
        title=title,
        topic=topic,
        duration_minutes=minutes,
        difficulty=data.get("difficulty") or LearningSession.Difficulty.MEDIUM,
        notes=data.get("notes") or "",
        resource_link=data.get("resourceLink") or "",
    )
    profile = user.learning_profile
    profile.xp += minutes * 2
    if profile.xp >= 1500:
        profile.rank = "Consistency Master"
    profile.save(update_fields=["xp", "rank"])
    return session


def toggle_goal(goal_id, user=None):
    user = ensure_profile(user) if user is not None else ensure_demo_data()
    goal = user.learning_goals.get(pk=goal_id)
    goal.completed = not goal.completed
    goal.save(update_fields=["completed"])
    return goal
