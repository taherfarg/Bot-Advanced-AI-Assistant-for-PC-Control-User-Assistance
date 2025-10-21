"""
LangChain tools for Calendar & Task Integration
Voice-controlled calendar, tasks, reminders, and deadlines
"""

from langchain.tools import tool
from tools.calendar_system import calendar_manager, CalendarEvent, Task
from datetime import datetime, timedelta
import re

def parse_datetime(text: str) -> datetime:
    """Parse a datetime from natural language text"""
    # Try various formats
    try:
        # Format: "tomorrow at 3pm"
        if "tomorrow" in text.lower():
            tomorrow = datetime.now() + timedelta(days=1)
            time_match = re.search(r'(\d+)\s*(am|pm)', text.lower())
            if time_match:
                hour = int(time_match.group(1))
                if time_match.group(2) == 'pm' and hour < 12:
                    hour += 12
                return tomorrow.replace(hour=hour, minute=0, second=0, microsecond=0)
            return tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
        
        # Format: "today at 3pm"
        if "today" in text.lower():
            today = datetime.now()
            time_match = re.search(r'(\d+)\s*(am|pm)', text.lower())
            if time_match:
                hour = int(time_match.group(1))
                if time_match.group(2) == 'pm' and hour < 12:
                    hour += 12
                return today.replace(hour=hour, minute=0, second=0, microsecond=0)
            return today
        
        # Format: "next monday"
        if "next" in text.lower():
            days_ahead = 7
            today = datetime.now()
            return today + timedelta(days=days_ahead)
        
        # Default: return now
        return datetime.now()
    except:
        return datetime.now()

@tool("add_calendar_event", return_direct=True)
def add_calendar_event_tool(title: str, start_time_text: str, duration_minutes: int = 60,
                            description: str = "", location: str = "") -> str:
    """
    Add a calendar event.
    
    Args:
        title: Event title
        start_time_text: Start time (e.g., "tomorrow at 3pm", "today at 2pm")
        duration_minutes: Duration in minutes (default: 60)
        description: Event description (optional)
        location: Event location (optional)
    
    Examples:
    - "Add event Team Meeting tomorrow at 3pm"
    - "Schedule Doctor Appointment next Monday at 10am for 30 minutes"
    - "Add calendar event Lunch with Sarah today at noon"
    """
    try:
        start_time = parse_datetime(start_time_text)
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        event = CalendarEvent(
            title=title,
            start_time=start_time,
            end_time=end_time,
            description=description,
            location=location
        )
        
        calendar_manager.add_event(event)
        
        return f"✅ Added event: **{title}**\n   Start: {start_time.strftime('%Y-%m-%d %I:%M %p')}\n   Duration: {duration_minutes} minutes"
    
    except Exception as e:
        return f"Error adding event: {str(e)}"

@tool("show_today_events", return_direct=True)
def show_today_events_tool() -> str:
    """
    Show today's calendar events.
    
    Examples:
    - "What's on my calendar today?"
    - "Show today's events"
    - "What do I have scheduled today?"
    """
    try:
        events = calendar_manager.get_events_today()
        
        if not events:
            return "📅 No events scheduled for today."
        
        result = f"📅 **Today's Events ({len(events)}):**\n\n"
        
        sorted_events = sorted(events, key=lambda e: e.start_time)
        
        for event in sorted_events:
            result += f"**{event.start_time.strftime('%I:%M %p')} - {event.title}**\n"
            if event.location:
                result += f"   📍 {event.location}\n"
            if event.description:
                result += f"   📝 {event.description}\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error showing events: {str(e)}"

@tool("show_upcoming_events", return_direct=True)
def show_upcoming_events_tool(days: int = 7) -> str:
    """
    Show upcoming events for the next N days.
    
    Args:
        days: Number of days to show (default: 7)
    
    Examples:
    - "Show upcoming events"
    - "What's on my calendar this week?"
    - "Show events for the next 14 days"
    """
    try:
        events = calendar_manager.get_upcoming_events(days=days)
        
        if not events:
            return f"📅 No events scheduled for the next {days} days."
        
        result = f"📅 **Upcoming Events (Next {days} Days):**\n\n"
        
        for event in events:
            result += f"**{event.start_time.strftime('%b %d, %I:%M %p')} - {event.title}**\n"
            if event.location:
                result += f"   📍 {event.location}\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error showing upcoming events: {str(e)}"

@tool("add_task", return_direct=True)
def add_task_tool(title: str, priority: str = "medium", due_date_text: str = "",
                  description: str = "", tags: str = "") -> str:
    """
    Add a new task/todo item.
    
    Args:
        title: Task title
        priority: Priority level ('low', 'medium', 'high') default: 'medium'
        due_date_text: Due date (e.g., "tomorrow", "next week") optional
        description: Task description (optional)
        tags: Comma-separated tags (optional)
    
    Examples:
    - "Add task Finish report with high priority"
    - "Create todo Buy groceries"
    - "Add task Call dentist due tomorrow"
    """
    try:
        due_date = parse_datetime(due_date_text) if due_date_text else None
        tag_list = [t.strip() for t in tags.split(',')] if tags else []
        
        task = Task(
            title=title,
            description=description,
            priority=priority.lower(),
            due_date=due_date,
            tags=tag_list
        )
        
        calendar_manager.add_task(task)
        
        priority_icon = "🔴" if priority.lower() == "high" else "🟡" if priority.lower() == "medium" else "🟢"
        
        result = f"✅ Added task: {priority_icon} **{title}**\n"
        if due_date:
            result += f"   Due: {due_date.strftime('%b %d, %Y')}\n"
        if tags:
            result += f"   Tags: {tags}\n"
        
        return result
    
    except Exception as e:
        return f"Error adding task: {str(e)}"

@tool("show_tasks", return_direct=True)
def show_tasks_tool(completed: bool = False, priority: str = "") -> str:
    """
    Show tasks/todo list.
    
    Args:
        completed: Show completed tasks (default: False, shows pending)
        priority: Filter by priority ('low', 'medium', 'high') optional
    
    Examples:
    - "Show my tasks"
    - "List pending tasks"
    - "Show high priority tasks"
    - "Show completed tasks"
    """
    try:
        if priority:
            tasks = calendar_manager.get_tasks_by_priority(priority.lower())
        else:
            tasks = calendar_manager.get_tasks(completed=completed)
        
        if not tasks:
            status = "completed" if completed else "pending"
            return f"📝 No {status} tasks."
        
        status = "Completed" if completed else "Pending"
        result = f"📝 **{status} Tasks ({len(tasks)}):**\n\n"
        
        for task in sorted(tasks, key=lambda t: (t.priority != 'high', t.due_date or datetime.max)):
            priority_icon = "🔴" if task.priority == "high" else "🟡" if task.priority == "medium" else "🟢"
            check_icon = "✅" if task.completed else "⬜"
            
            result += f"{check_icon} {priority_icon} **{task.title}**\n"
            if task.due_date:
                days_until = (task.due_date - datetime.now()).days
                if days_until < 0:
                    result += f"   ⚠️ OVERDUE by {abs(days_until)} days\n"
                elif days_until == 0:
                    result += f"   ⏰ Due TODAY\n"
                else:
                    result += f"   Due: {task.due_date.strftime('%b %d')} ({days_until} days)\n"
            if task.tags:
                result += f"   🏷️ {', '.join(task.tags)}\n"
            result += "\n"
        
        return result
    
    except Exception as e:
        return f"Error showing tasks: {str(e)}"

@tool("complete_task", return_direct=True)
def complete_task_tool(task_title: str) -> str:
    """
    Mark a task as completed.
    
    Args:
        task_title: Title of the task to complete (partial match)
    
    Examples:
    - "Complete task Finish report"
    - "Mark task Buy groceries as done"
    - "Finish task Call dentist"
    """
    try:
        # Find task by title
        tasks = calendar_manager.get_pending_tasks()
        matching_task = None
        
        for task in tasks:
            if task_title.lower() in task.title.lower():
                matching_task = task
                break
        
        if not matching_task:
            return f"❌ Task not found: '{task_title}'"
        
        calendar_manager.complete_task(matching_task.id)
        
        return f"✅ Completed task: **{matching_task.title}**"
    
    except Exception as e:
        return f"Error completing task: {str(e)}"

@tool("delete_task", return_direct=True)
def delete_task_tool(task_title: str) -> str:
    """
    Delete a task.
    
    Args:
        task_title: Title of the task to delete (partial match)
    
    Examples:
    - "Delete task Old reminder"
    - "Remove task Cancelled meeting"
    """
    try:
        # Find task by title
        tasks = calendar_manager.tasks
        matching_task = None
        
        for task in tasks:
            if task_title.lower() in task.title.lower():
                matching_task = task
                break
        
        if not matching_task:
            return f"❌ Task not found: '{task_title}'"
        
        calendar_manager.delete_task(matching_task.id)
        
        return f"✅ Deleted task: **{matching_task.title}**"
    
    except Exception as e:
        return f"Error deleting task: {str(e)}"

@tool("show_overdue_tasks", return_direct=True)
def show_overdue_tasks_tool() -> str:
    """
    Show overdue tasks.
    
    Examples:
    - "Show overdue tasks"
    - "What tasks are overdue?"
    - "List late tasks"
    """
    try:
        tasks = calendar_manager.get_overdue_tasks()
        
        if not tasks:
            return "✅ No overdue tasks!"
        
        result = f"⚠️ **Overdue Tasks ({len(tasks)}):**\n\n"
        
        for task in sorted(tasks, key=lambda t: t.due_date):
            priority_icon = "🔴" if task.priority == "high" else "🟡" if task.priority == "medium" else "🟢"
            days_overdue = (datetime.now() - task.due_date).days
            
            result += f"{priority_icon} **{task.title}**\n"
            result += f"   ⚠️ Overdue by {days_overdue} days (Due: {task.due_date.strftime('%b %d')})\n\n"
        
        return result
    
    except Exception as e:
        return f"Error showing overdue tasks: {str(e)}"

@tool("show_upcoming_deadlines", return_direct=True)
def show_upcoming_deadlines_tool(days: int = 7) -> str:
    """
    Show tasks with upcoming deadlines.
    
    Args:
        days: Number of days to look ahead (default: 7)
    
    Examples:
    - "Show upcoming deadlines"
    - "What deadlines are coming up?"
    - "Show deadlines for next 14 days"
    """
    try:
        tasks = calendar_manager.get_upcoming_deadlines(days=days)
        
        if not tasks:
            return f"📅 No deadlines in the next {days} days."
        
        result = f"⏰ **Upcoming Deadlines (Next {days} Days):**\n\n"
        
        for task in tasks:
            priority_icon = "🔴" if task.priority == "high" else "🟡" if task.priority == "medium" else "🟢"
            days_until = (task.due_date - datetime.now()).days
            
            result += f"{priority_icon} **{task.title}**\n"
            result += f"   Due: {task.due_date.strftime('%b %d')} ({days_until} days)\n\n"
        
        return result
    
    except Exception as e:
        return f"Error showing deadlines: {str(e)}"

@tool("show_calendar_stats", return_direct=True)
def show_calendar_stats_tool() -> str:
    """
    Show calendar and task statistics.
    
    Examples:
    - "Show calendar statistics"
    - "What are my task stats?"
    - "Calendar summary"
    """
    try:
        stats = calendar_manager.get_stats()
        
        result = "📊 **Calendar & Task Statistics:**\n\n"
        
        result += "**📅 Events:**\n"
        result += f"   Total Events: {stats['total_events']}\n"
        result += f"   Today: {stats['today_events']}\n"
        result += f"   Next 7 Days: {stats['upcoming_events_7days']}\n\n"
        
        result += "**📝 Tasks:**\n"
        result += f"   Total Tasks: {stats['total_tasks']}\n"
        result += f"   Pending: {stats['pending_tasks']}\n"
        result += f"   Completed: {stats['completed_tasks']}\n"
        result += f"   Overdue: {stats['overdue_tasks']}\n"
        result += f"   High Priority: {stats['high_priority_tasks']}\n"
        result += f"   Completion Rate: {stats['completion_rate']}%\n"
        
        return result
    
    except Exception as e:
        return f"Error getting calendar stats: {str(e)}"

