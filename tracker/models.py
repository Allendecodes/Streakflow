from django.db import models
from django.utils import timezone


CATEGORY_CHOICES = [
    ('habits', 'Daily Habits'),
    ('study', 'Study Session'),
    ('work', 'Deep Work'),
    ('exercise', 'Exercise / Health'),
]

CATEGORY_ICONS = {
    'habits': '✦',
    'study': '◈',
    'work': '▣',
    'exercise': '◉',
}

CATEGORY_POINTS = {
    'habits': 10,
    'study': 15,
    'work': 20,
    'exercise': 12,
}


class Task(models.Model):
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='habits')
    scheduled_time = models.TimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(default=30)
    is_complete = models.BooleanField(default=False)
    date = models.DateField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    points = models.IntegerField(default=0)

    class Meta:
        ordering = ['scheduled_time', 'id']

    def __str__(self):
        return f"{self.title} ({self.date})"

    def save(self, *args, **kwargs):
        if not self.points:
            self.points = CATEGORY_POINTS.get(self.category, 10)
        super().save(*args, **kwargs)


class DailyLog(models.Model):
    date = models.DateField(unique=True, default=timezone.now)
    tasks_total = models.IntegerField(default=0)
    tasks_done = models.IntegerField(default=0)
    points_earned = models.IntegerField(default=0)
    all_complete = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"Log {self.date}: {self.tasks_done}/{self.tasks_total}"

    @property
    def completion_percent(self):
        if self.tasks_total == 0:
            return 0
        return int((self.tasks_done / self.tasks_total) * 100)


class StreakProfile(models.Model):
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    total_points = models.IntegerField(default=0)
    last_active_date = models.DateField(null=True, blank=True)
    level = models.IntegerField(default=1)

    def __str__(self):
        return f"Streak: {self.current_streak} days | Points: {self.total_points}"

    @property
    def level_name(self):
        levels = {
            1: 'Novice', 2: 'Apprentice', 3: 'Practitioner',
            4: 'Expert', 5: 'Master', 6: 'Legend'
        }
        return levels.get(self.level, 'Legend')

    @property
    def points_to_next_level(self):
        thresholds = [0, 100, 300, 600, 1000, 1500, 2500]
        if self.level < len(thresholds):
            return thresholds[self.level] - self.total_points
        return 0

    @property
    def level_progress_percent(self):
        thresholds = [0, 100, 300, 600, 1000, 1500, 2500]
        if self.level >= len(thresholds):
            return 100
        current_min = thresholds[self.level - 1]
        current_max = thresholds[self.level]
        earned = self.total_points - current_min
        needed = current_max - current_min
        return min(100, int((earned / needed) * 100))

    def update_level(self):
        thresholds = [0, 100, 300, 600, 1000, 1500, 2500]
        for i, t in enumerate(thresholds):
            if self.total_points >= t:
                self.level = i + 1
        self.save()
