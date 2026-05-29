from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import ToDoItem
import calendar
from datetime import date, timedelta

def home(request):
    items = ToDoItem.objects.all()
    total = items.count()
    completed = items.filter(completed=True).count()
    pending = total - completed

    today = timezone.localdate()
    cal = calendar.Calendar()
    month_days = cal.monthdayscalendar(today.year, today.month)
    due_dates = set(
        items.filter(due_date__year=today.year, due_date__month=today.month)
        .values_list("due_date", flat=True)
    )
    calendar_weeks = [
        [
            {"day": d, "has_task": date(today.year, today.month, d) in due_dates if d else False,
             "is_today": d == today.day}
            for d in week
        ]
        for week in month_days
    ]

    upcoming = items.filter(
        due_date__gte=today, due_date__lte=today + timedelta(days=7)
    ).order_by("due_date")[:5]

    completion_rate = round(completed / total * 100) if total else 0

    start_of_month = today.replace(day=1)
    month_items = items.filter(created_at__date__gte=start_of_month)
    day_counts = {}
    for item in month_items:
        d = item.created_at.date()
        day_counts[d] = day_counts.get(d, 0) + 1
    days_data = [{"day": d.isoformat(), "count": c} for d, c in sorted(day_counts.items())]
    max_count = max((c for c in day_counts.values()), default=1)

    return render(request, "home.html", {
        "total_todos": total,
        "completed_todos": completed,
        "pending_todos": pending,
        "recent_todos": items.order_by("-created_at")[:5],
        "calendar_weeks": calendar_weeks,
        "current_month": today.strftime("%B %Y"),
        "upcoming_todos": upcoming,
        "completion_rate": completion_rate,
        "chart_days": list(days_data),
        "chart_max": max_count,
        "today": today,
    })

def todos(request):
    items = ToDoItem.objects.all()
    return render(request, "todos.html", {"todos": items})

def add_todo(request):
    if request.method == "POST":
        title = request.POST.get("title")
        due = request.POST.get("due_date")
        if title:
            kwargs = {"title": title}
            if due:
                kwargs["due_date"] = due
            ToDoItem.objects.create(**kwargs)
    return redirect("Todos")

def toggle_todo(request, id):
    todo = get_object_or_404(ToDoItem, id=id)
    todo.completed = not todo.completed
    todo.completed_at = timezone.now() if todo.completed else None
    todo.save()
    return redirect("Todos")

def edit_todo(request, id):
    todo = get_object_or_404(ToDoItem, id=id)
    if request.method == "POST":
        title = request.POST.get("title")
        due = request.POST.get("due_date")
        if title:
            todo.title = title
            todo.due_date = due if due else None
            todo.save()
    return redirect("Todos")

def delete_todo(request, id):
    todo = get_object_or_404(ToDoItem, id=id)
    todo.delete()
    return redirect("Todos")