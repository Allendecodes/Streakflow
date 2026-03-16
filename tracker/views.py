from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import date, timedelta

from .models import Task, DailyLog, StreakProfile, CATEGORY_ICONS, CATEGORY_POINTS
from .forms import TaskForm


def get_or_create_profile():
    profile, _ = StreakProfile.objects.get_or_create(pk=1)
    return profile


def update_daily_log(log_date=None):
    if log_date is None:
        log_date = date.today()
    tasks = Task.objects.filter(date=log_date)
    total = tasks.count()
    done = tasks.filter(is_complete=True).count()
    points = sum(t.points for t in tasks.filter(is_complete=True))
    all_complete = total > 0 and done == total
    if all_complete:
        points += 25  # bonus
    log, _ = DailyLog.objects.get_or_create(date=log_date)
    log.tasks_total = total
    log.tasks_done = done
    log.points_earned = points
    log.all_complete = all_complete
    log.save()
    return log


def update_streak(profile):
    today = date.today()
    yesterday = today - timedelta(days=1)
    last = profile.last_active_date

    if last == today:
        return
    elif last == yesterday:
        profile.current_streak += 1
    else:
        profile.current_streak = 1

    if profile.current_streak > profile.longest_streak:
        profile.longest_streak = profile.current_streak

    profile.last_active_date = today
    profile.save()
    profile.update_level()


def dashboard(request):
    today = date.today()
    profile = get_or_create_profile()
    today_tasks = Task.objects.filter(date=today)
    total = today_tasks.count()
    done = today_tasks.filter(is_complete=True).count()
    completion = int((done / total * 100)) if total else 0

    # Weekly data for chart
    week_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        log = DailyLog.objects.filter(date=d).first()
        week_data.append({
            'day': d.strftime('%a'),
            'points': log.points_earned if log else 0,
            'percent': log.completion_percent if log else 0,
        })

    # Recent logs
    recent_logs = DailyLog.objects.all()[:7]

    context = {
        'profile': profile,
        'today_tasks': today_tasks,
        'total': total,
        'done': done,
        'completion': completion,
        'week_data': json.dumps(week_data),
        'recent_logs': recent_logs,
        'today': today,
        'category_icons': CATEGORY_ICONS,
        'form': TaskForm(initial={'date': today}),
    }
    return render(request, 'tracker/dashboard.html', context)


def add_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'task': {
                        'id': task.id,
                        'title': task.title,
                        'category': task.category,
                        'category_icon': CATEGORY_ICONS.get(task.category, '•'),
                        'scheduled_time': task.scheduled_time.strftime('%H:%M') if task.scheduled_time else '',
                        'duration_minutes': task.duration_minutes,
                        'points': task.points,
                        'is_complete': task.is_complete,
                    }
                })
            return redirect('dashboard')
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'errors': form.errors})
    return redirect('dashboard')


@require_POST
def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.is_complete = not task.is_complete
    if task.is_complete:
        task.completed_at = timezone.now()
    else:
        task.completed_at = None
    task.save()

    profile = get_or_create_profile()

    # Recalculate today's points
    today = date.today()
    today_tasks = Task.objects.filter(date=today)
    total = today_tasks.count()
    done_tasks = today_tasks.filter(is_complete=True)
    done = done_tasks.count()
    points_earned = sum(t.points for t in done_tasks)
    all_complete = total > 0 and done == total
    if all_complete:
        points_earned += 25

    # Update streak points
    profile.total_points = sum(
        log.points_earned for log in DailyLog.objects.all()
    ) + points_earned
    if all_complete:
        update_streak(profile)
    profile.update_level()

    log, _ = DailyLog.objects.get_or_create(date=today)
    log.tasks_total = total
    log.tasks_done = done
    log.points_earned = points_earned
    log.all_complete = all_complete
    log.save()

    streak_bonus = profile.current_streak * 5 if all_complete else 0

    return JsonResponse({
        'success': True,
        'is_complete': task.is_complete,
        'points': task.points,
        'total_points': profile.total_points,
        'current_streak': profile.current_streak,
        'level': profile.level,
        'level_name': profile.level_name,
        'level_progress': profile.level_progress_percent,
        'done': done,
        'total': total,
        'completion': int(done / total * 100) if total else 0,
        'all_complete': all_complete,
        'streak_bonus': streak_bonus,
        'daily_points': points_earned,
    })


@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    return JsonResponse({'success': True})


def schedule_view(request):
    today = date.today()
    selected_date_str = request.GET.get('date', today.isoformat())
    try:
        selected_date = date.fromisoformat(selected_date_str)
    except ValueError:
        selected_date = today

    tasks = Task.objects.filter(date=selected_date)
    profile = get_or_create_profile()

    context = {
        'tasks': tasks,
        'selected_date': selected_date,
        'profile': profile,
        'category_icons': CATEGORY_ICONS,
        'form': TaskForm(initial={'date': selected_date}),
    }
    return render(request, 'tracker/schedule.html', context)
