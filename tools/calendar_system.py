"""
Calendar & Task Integration System for Bot AI Assistant
Provides calendar management, task/todo lists, reminders, and deadline tracking
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

class CalendarEvent:
    """Represents a calendar event"""
    
    def __init__(self, title: str, start_time: datetime, end_time: datetime = None,
                 description: str = "", location: str = "", reminder_minutes: int = 15):
        self.title = title
        self.start_time = start_time
        self.end_time = end_time or (start_time + timedelta(hours=1))
        self.description = description
        self.location = location
        self.reminder_minutes = reminder_minutes
        self.id = datetime.now().timestamp()
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat(),
            'description': self.description,
            'location': self.location,
            'reminder_minutes': self.reminder_minutes
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'CalendarEvent':
        event = CalendarEvent(
            title=data['title'],
            start_time=datetime.fromisoformat(data['start_time']),
            end_time=datetime.fromisoformat(data['end_time']),
            description=data.get('description', ''),
            location=data.get('location', ''),
            reminder_minutes=data.get('reminder_minutes', 15)
        )
        event.id = data.get('id', event.id)
        return event

class Task:
    """Represents a task/todo item"""
    
    def __init__(self, title: str, description: str = "", priority: str = "medium",
                 due_date: Optional[datetime] = None, tags: List[str] = None):
        self.title = title
        self.description = description
        self.priority = priority  # low, medium, high
        self.due_date = due_date
        self.tags = tags or []
        self.completed = False
        self.created_at = datetime.now()
        self.completed_at = None
        self.id = datetime.now().timestamp()
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'tags': self.tags,
            'completed': self.completed,
            'created_at': self.created_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Task':
        task = Task(
            title=data['title'],
            description=data.get('description', ''),
            priority=data.get('priority', 'medium'),
            due_date=datetime.fromisoformat(data['due_date']) if data.get('due_date') else None,
            tags=data.get('tags', [])
        )
        task.id = data.get('id', task.id)
        task.completed = data.get('completed', False)
        task.created_at = datetime.fromisoformat(data.get('created_at', task.created_at.isoformat()))
        task.completed_at = datetime.fromisoformat(data['completed_at']) if data.get('completed_at') else None
        return task

class CalendarManager:
    """Manages calendar events and tasks"""
    
    def __init__(self, calendar_file: str = "calendar_data.json"):
        self.calendar_file = calendar_file
        self.events: List[CalendarEvent] = []
        self.tasks: List[Task] = []
        self.load_data()
    
    def load_data(self):
        """Load calendar and tasks from file"""
        try:
            if os.path.exists(self.calendar_file):
                with open(self.calendar_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.events = [CalendarEvent.from_dict(e) for e in data.get('events', [])]
                    self.tasks = [Task.from_dict(t) for t in data.get('tasks', [])]
        except Exception as e:
            logging.error(f"Error loading calendar data: {e}")
            self.events = []
            self.tasks = []
    
    def save_data(self):
        """Save calendar and tasks to file"""
        try:
            data = {
                'events': [e.to_dict() for e in self.events],
                'tasks': [t.to_dict() for t in self.tasks]
            }
            with open(self.calendar_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f"Error saving calendar data: {e}")
    
    # Event Management
    def add_event(self, event: CalendarEvent) -> str:
        """Add a calendar event"""
        self.events.append(event)
        self.save_data()
        return str(event.id)
    
    def get_events(self, start_date: datetime = None, end_date: datetime = None) -> List[CalendarEvent]:
        """Get events within a date range"""
        if not start_date:
            start_date = datetime.now()
        if not end_date:
            end_date = start_date + timedelta(days=30)
        
        return [e for e in self.events if start_date <= e.start_time <= end_date]
    
    def get_events_today(self) -> List[CalendarEvent]:
        """Get today's events"""
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        return self.get_events(today_start, today_end)
    
    def get_upcoming_events(self, days: int = 7) -> List[CalendarEvent]:
        """Get upcoming events for the next N days"""
        start = datetime.now()
        end = start + timedelta(days=days)
        return sorted(self.get_events(start, end), key=lambda e: e.start_time)
    
    def delete_event(self, event_id: float) -> bool:
        """Delete an event"""
        for i, event in enumerate(self.events):
            if event.id == event_id:
                del self.events[i]
                self.save_data()
                return True
        return False
    
    # Task Management
    def add_task(self, task: Task) -> str:
        """Add a task"""
        self.tasks.append(task)
        self.save_data()
        return str(task.id)
    
    def get_tasks(self, completed: Optional[bool] = None, priority: Optional[str] = None,
                  tag: Optional[str] = None) -> List[Task]:
        """Get tasks with filters"""
        tasks = self.tasks
        
        if completed is not None:
            tasks = [t for t in tasks if t.completed == completed]
        
        if priority:
            tasks = [t for t in tasks if t.priority == priority]
        
        if tag:
            tasks = [t for t in tasks if tag in t.tags]
        
        return tasks
    
    def get_pending_tasks(self) -> List[Task]:
        """Get all pending (incomplete) tasks"""
        return self.get_tasks(completed=False)
    
    def get_overdue_tasks(self) -> List[Task]:
        """Get overdue tasks"""
        now = datetime.now()
        return [t for t in self.get_pending_tasks() if t.due_date and t.due_date < now]
    
    def get_tasks_by_priority(self, priority: str) -> List[Task]:
        """Get tasks by priority"""
        return sorted(self.get_tasks(priority=priority, completed=False),
                     key=lambda t: t.due_date or datetime.max)
    
    def complete_task(self, task_id: float) -> bool:
        """Mark a task as completed"""
        for task in self.tasks:
            if task.id == task_id:
                task.completed = True
                task.completed_at = datetime.now()
                self.save_data()
                return True
        return False
    
    def uncomplete_task(self, task_id: float) -> bool:
        """Mark a task as incomplete"""
        for task in self.tasks:
            if task.id == task_id:
                task.completed = False
                task.completed_at = None
                self.save_data()
                return True
        return False
    
    def delete_task(self, task_id: float) -> bool:
        """Delete a task"""
        for i, task in enumerate(self.tasks):
            if task.id == task_id:
                del self.tasks[i]
                self.save_data()
                return True
        return False
    
    def update_task(self, task_id: float, **kwargs) -> bool:
        """Update task properties"""
        for task in self.tasks:
            if task.id == task_id:
                for key, value in kwargs.items():
                    if hasattr(task, key):
                        setattr(task, key, value)
                self.save_data()
                return True
        return False
    
    # Reminders & Deadlines
    def get_upcoming_reminders(self) -> List[CalendarEvent]:
        """Get events with upcoming reminders"""
        now = datetime.now()
        upcoming = []
        
        for event in self.events:
            reminder_time = event.start_time - timedelta(minutes=event.reminder_minutes)
            if now <= reminder_time <= now + timedelta(hours=24):
                upcoming.append(event)
        
        return sorted(upcoming, key=lambda e: e.start_time)
    
    def get_upcoming_deadlines(self, days: int = 7) -> List[Task]:
        """Get tasks with upcoming deadlines"""
        now = datetime.now()
        deadline = now + timedelta(days=days)
        
        tasks = [t for t in self.get_pending_tasks()
                if t.due_date and now <= t.due_date <= deadline]
        
        return sorted(tasks, key=lambda t: t.due_date)
    
    def get_stats(self) -> Dict:
        """Get calendar and task statistics"""
        pending_tasks = self.get_pending_tasks()
        completed_tasks = self.get_tasks(completed=True)
        overdue_tasks = self.get_overdue_tasks()
        upcoming_events = self.get_upcoming_events(days=7)
        
        return {
            'total_events': len(self.events),
            'upcoming_events_7days': len(upcoming_events),
            'today_events': len(self.get_events_today()),
            'total_tasks': len(self.tasks),
            'pending_tasks': len(pending_tasks),
            'completed_tasks': len(completed_tasks),
            'overdue_tasks': len(overdue_tasks),
            'completion_rate': round((len(completed_tasks) / len(self.tasks) * 100), 1) if self.tasks else 0,
            'high_priority_tasks': len([t for t in pending_tasks if t.priority == 'high'])
        }

# Global calendar manager instance
calendar_manager = CalendarManager()

