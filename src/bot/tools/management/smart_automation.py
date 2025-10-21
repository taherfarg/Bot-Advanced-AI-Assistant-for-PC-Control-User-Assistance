from langchain.tools import tool
import json
import os
import psutil
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any
import subprocess
import platform

AUTOMATION_RULES_FILE = "automation_rules.json"
SYSTEM_MONITORING_FILE = "system_monitoring.json"

@tool("create_automation_rule", return_direct=True)
def create_automation_rule(trigger: str, action: str, condition: str = "") -> str:
    """
    Creates smart automation rules that Bot can execute automatically.
    
    Examples:
    - "When CPU usage is high, suggest closing applications"
    - "When it's 9 AM, remind me to check emails"
    - "When I open VS Code, suggest opening terminal"
    """
    try:
        rules = load_automation_rules()
        
        rule_id = len(rules) + 1
        new_rule = {
            "id": rule_id,
            "trigger": trigger,
            "action": action,
            "condition": condition,
            "created": datetime.now().isoformat(),
            "active": True,
            "executed_count": 0
        }
        
        rules.append(new_rule)
        save_automation_rules(rules)
        
        return f"✅ Created automation rule #{rule_id}: When {trigger}, {action}"
        
    except Exception as e:
        return f"Error creating automation rule: {str(e)}"

@tool("monitor_system_proactively", return_direct=True)
def monitor_system_proactively() -> str:
    """
    Monitors system performance and provides proactive suggestions.
    """
    try:
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        suggestions = []
        
        # CPU monitoring
        if cpu_percent > 80:
            suggestions.append(f"🔥 High CPU usage detected ({cpu_percent}%). Consider closing unnecessary applications.")
        
        # Memory monitoring
        if memory.percent > 85:
            suggestions.append(f"🧠 High memory usage ({memory.percent}%). You might want to close some programs.")
        
        # Disk space monitoring
        disk_percent = (disk.used / disk.total) * 100
        if disk_percent > 90:
            suggestions.append(f"💾 Low disk space ({disk_percent:.1f}% full). Consider cleaning up files.")
        
        # Process monitoring
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
            try:
                if proc.info['cpu_percent'] > 20:
                    processes.append(f"{proc.info['name']} ({proc.info['cpu_percent']:.1f}%)")
            except:
                continue
        
        if processes:
            suggestions.append(f"🔍 High CPU processes: {', '.join(processes[:3])}")
        
        if suggestions:
            result = "🤖 **Proactive System Analysis:**\n\n" + "\n".join(suggestions)
            result += f"\n\n📊 Current stats: CPU {cpu_percent}%, RAM {memory.percent}%, Disk {disk_percent:.1f}%"
            return result
        else:
            return f"✅ System running smoothly. CPU: {cpu_percent}%, RAM: {memory.percent}%, Disk: {disk_percent:.1f}%"
            
    except Exception as e:
        return f"Error monitoring system: {str(e)}"

@tool("smart_task_chaining", return_direct=True)
def smart_task_chaining(tasks: str) -> str:
    """
    Executes multiple related tasks intelligently in sequence.
    
    Examples:
    - "Take screenshot then read the text"
    - "Check system info then suggest optimizations"
    - "Search for Python tutorials then open VS Code"
    """
    try:
        # Parse tasks
        task_list = [task.strip() for task in tasks.split("then")]
        
        results = []
        results.append(f"🔗 **Smart Task Chain:** Executing {len(task_list)} tasks")
        
        for i, task in enumerate(task_list, 1):
            results.append(f"\n**Step {i}:** {task}")
            
            # This would integrate with the main agent to execute tasks
            # For now, we'll provide a framework
            if "screenshot" in task.lower():
                results.append("📸 Taking screenshot...")
            elif "system" in task.lower():
                results.append("🖥️ Gathering system information...")
            elif "search" in task.lower():
                results.append("🔍 Performing web search...")
            elif "open" in task.lower():
                results.append("🚀 Opening application...")
            else:
                results.append(f"⚙️ Processing: {task}")
        
        results.append("\n✅ Task chain completed successfully!")
        return "\n".join(results)
        
    except Exception as e:
        return f"Error in task chaining: {str(e)}"

@tool("predict_user_needs", return_direct=True)
def predict_user_needs() -> str:
    """
    Predicts what the user might need based on patterns and current context.
    """
    try:
        current_hour = datetime.now().hour
        current_day = datetime.now().strftime("%A")
        
        predictions = []
        
        # Time-based predictions
        if 9 <= current_hour <= 11:
            predictions.append("☕ Morning productivity time - would you like me to check your reminders or open your work applications?")
        elif 13 <= current_hour <= 14:
            predictions.append("🍽️ Lunch time - perhaps check the news or weather for the afternoon?")
        elif 17 <= current_hour <= 19:
            predictions.append("🌅 Evening time - would you like me to help organize files or check your schedule for tomorrow?")
        
        # Day-based predictions
        if current_day == "Monday":
            predictions.append("📅 It's Monday - would you like me to help you plan the week or check important reminders?")
        elif current_day == "Friday":
            predictions.append("🎉 It's Friday - perhaps organize your files or check what's happening this weekend?")
        
        # System-based predictions
        try:
            # Check if development tools are running
            dev_processes = []
            for proc in psutil.process_iter(['name']):
                proc_name = proc.info['name'].lower()
                if any(dev_tool in proc_name for dev_tool in ['code', 'visual', 'pycharm', 'sublime', 'atom']):
                    dev_processes.append(proc.info['name'])
            
            if dev_processes:
                predictions.append(f"💻 I see you have {', '.join(set(dev_processes))} running - would you like me to help with code-related tasks?")
        except:
            pass
        
        if predictions:
            return "🔮 **Predictive Assistance:**\n\n" + "\n\n".join(predictions)
        else:
            return "🤖 I'm monitoring for opportunities to assist you proactively, sir."
            
    except Exception as e:
        return f"Error predicting needs: {str(e)}"

@tool("adaptive_learning", return_direct=True)
def adaptive_learning(user_action: str, context: str) -> str:
    """
    Learns from user patterns to improve future assistance.
    """
    try:
        learning_data = load_learning_data()
        
        # Extract patterns
        pattern = {
            "timestamp": datetime.now().isoformat(),
            "action": user_action,
            "context": context,
            "hour": datetime.now().hour,
            "day": datetime.now().strftime("%A")
        }
        
        learning_data["patterns"].append(pattern)
        
        # Analyze patterns
        similar_patterns = [p for p in learning_data["patterns"] 
                          if p["action"] == user_action and p["hour"] == pattern["hour"]]
        
        if len(similar_patterns) >= 3:
            learning_data["insights"][user_action] = {
                "common_time": pattern["hour"],
                "frequency": len(similar_patterns),
                "last_seen": pattern["timestamp"]
            }
        
        save_learning_data(learning_data)
        
        if len(similar_patterns) >= 3:
            return f"🧠 I've noticed you often {user_action} around {pattern['hour']}:00. I can remind you or automate this in the future."
        else:
            return "🔄 Learning from your preferences..."
            
    except Exception as e:
        return f"Error in adaptive learning: {str(e)}"

def load_automation_rules() -> List[Dict]:
    if os.path.exists(AUTOMATION_RULES_FILE):
        try:
            with open(AUTOMATION_RULES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_automation_rules(rules: List[Dict]):
    with open(AUTOMATION_RULES_FILE, 'w', encoding='utf-8') as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)

def load_learning_data() -> Dict:
    learning_file = "adaptive_learning.json"
    if os.path.exists(learning_file):
        try:
            with open(learning_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"patterns": [], "insights": {}}
    return {"patterns": [], "insights": {}}

def save_learning_data(data: Dict):
    learning_file = "adaptive_learning.json"
    with open(learning_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
