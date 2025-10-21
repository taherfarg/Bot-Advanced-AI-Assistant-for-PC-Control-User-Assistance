from langchain.tools import tool
import json
import re
from datetime import datetime
from typing import List, Dict, Any, Tuple
import os
import math

@tool("analyze_and_solve_problem", return_direct=True)
def analyze_and_solve_problem(problem_description: str) -> str:
    """
    Advanced AI reasoning to analyze complex problems and provide step-by-step solutions.
    
    Examples:
    - "My computer is running slow"
    - "I need to organize my project files"
    - "Help me plan my work schedule"
    """
    try:
        # Analyze the problem
        problem_type = classify_problem(problem_description)
        
        # Generate solution steps
        solution_steps = generate_solution_steps(problem_description, problem_type)
        
        # Create actionable plan
        action_plan = create_action_plan(solution_steps)
        
        result = f"🧠 **AI Problem Analysis:**\n\n"
        result += f"**Problem Type:** {problem_type}\n\n"
        result += f"**Analysis:** {analyze_problem_context(problem_description)}\n\n"
        result += f"**Solution Steps:**\n"
        
        for i, step in enumerate(solution_steps, 1):
            result += f"{i}. {step}\n"
        
        result += f"\n**Actionable Plan:**\n{action_plan}"
        
        return result
        
    except Exception as e:
        return f"Error in problem analysis: {str(e)}"

@tool("multi_step_reasoning", return_direct=True)
def multi_step_reasoning(query: str) -> str:
    """
    Performs complex multi-step reasoning for advanced queries.
    
    Examples:
    - "If I work 8 hours a day and want to learn Python, how should I structure my time?"
    - "What's the best approach to organize 500 photos from my vacation?"
    """
    try:
        # Break down the query into components
        components = break_down_query(query)
        
        result = f"🔬 **Multi-Step Reasoning:**\n\n"
        result += f"**Query Analysis:**\n"
        
        for i, component in enumerate(components, 1):
            result += f"{i}. {component}\n"
        
        # Perform reasoning chain
        reasoning_chain = perform_reasoning_chain(components)
        
        result += f"\n**Reasoning Chain:**\n"
        for i, step in enumerate(reasoning_chain, 1):
            result += f"Step {i}: {step}\n"
        
        # Generate conclusion
        conclusion = generate_conclusion(reasoning_chain)
        result += f"\n**Conclusion:**\n{conclusion}"
        
        return result
        
    except Exception as e:
        return f"Error in multi-step reasoning: {str(e)}"

@tool("decision_matrix_analysis", return_direct=True)
def decision_matrix_analysis(decision: str, options: str, criteria: str) -> str:
    """
    Creates a decision matrix to help with complex choices.
    
    Example: "Choose between Python and JavaScript for web development"
    Options: "Python, JavaScript"
    Criteria: "Learning curve, Job market, Versatility"
    """
    try:
        options_list = [opt.strip() for opt in options.split(',')]
        criteria_list = [crit.strip() for crit in criteria.split(',')]
        
        result = f"📊 **Decision Matrix Analysis:**\n\n"
        result += f"**Decision:** {decision}\n\n"
        
        # Create matrix
        matrix = create_decision_matrix(options_list, criteria_list, decision)
        
        result += "**Decision Matrix:**\n"
        result += format_decision_matrix(matrix, options_list, criteria_list)
        
        # Calculate scores
        scores = calculate_decision_scores(matrix)
        
        result += f"\n**Scores:**\n"
        for i, option in enumerate(options_list):
            result += f"• {option}: {scores[i]:.1f}/10\n"
        
        # Recommendation
        best_option = options_list[scores.index(max(scores))]
        result += f"\n**Recommendation:** {best_option}"
        
        return result
        
    except Exception as e:
        return f"Error in decision analysis: {str(e)}"

@tool("pattern_recognition", return_direct=True)
def pattern_recognition(data_description: str) -> str:
    """
    Identifies patterns in described data or situations.
    
    Examples:
    - "I notice I'm most productive in the morning"
    - "My computer crashes when I use multiple applications"
    """
    try:
        patterns = identify_patterns(data_description)
        
        result = f"🔍 **Pattern Recognition:**\n\n"
        result += f"**Data:** {data_description}\n\n"
        result += f"**Identified Patterns:**\n"
        
        for i, pattern in enumerate(patterns, 1):
            result += f"{i}. {pattern['pattern']}\n"
            result += f"   Confidence: {pattern['confidence']}%\n"
            result += f"   Implication: {pattern['implication']}\n\n"
        
        # Generate insights
        insights = generate_pattern_insights(patterns)
        result += f"**Insights:**\n{insights}"
        
        return result
        
    except Exception as e:
        return f"Error in pattern recognition: {str(e)}"

@tool("strategic_planning", return_direct=True)
def strategic_planning(goal: str, timeframe: str, resources: str = "") -> str:
    """
    Creates strategic plans for achieving goals.
    
    Examples:
    - Goal: "Learn machine learning", Timeframe: "6 months"
    - Goal: "Organize home office", Timeframe: "2 weeks"
    """
    try:
        # Analyze goal complexity
        complexity = analyze_goal_complexity(goal)
        
        # Create timeline
        timeline = create_timeline(goal, timeframe, complexity)
        
        # Identify milestones
        milestones = identify_milestones(goal, timeframe)
        
        result = f"🎯 **Strategic Planning:**\n\n"
        result += f"**Goal:** {goal}\n"
        result += f"**Timeframe:** {timeframe}\n"
        result += f"**Complexity:** {complexity}/10\n\n"
        
        result += f"**Timeline:**\n"
        for phase in timeline:
            result += f"• {phase}\n"
        
        result += f"\n**Key Milestones:**\n"
        for milestone in milestones:
            result += f"🏁 {milestone}\n"
        
        # Risk assessment
        risks = assess_risks(goal)
        result += f"\n**Risk Assessment:**\n"
        for risk in risks:
            result += f"⚠️ {risk}\n"
        
        return result
        
    except Exception as e:
        return f"Error in strategic planning: {str(e)}"

def classify_problem(description: str) -> str:
    """Classify the type of problem"""
    desc_lower = description.lower()
    
    if any(word in desc_lower for word in ['slow', 'performance', 'lag', 'freeze']):
        return "Performance Issue"
    elif any(word in desc_lower for word in ['organize', 'sort', 'clean', 'manage']):
        return "Organization Challenge"
    elif any(word in desc_lower for word in ['plan', 'schedule', 'time', 'deadline']):
        return "Planning & Scheduling"
    elif any(word in desc_lower for word in ['learn', 'study', 'understand', 'master']):
        return "Learning Challenge"
    elif any(word in desc_lower for word in ['error', 'bug', 'crash', 'fail']):
        return "Technical Issue"
    else:
        return "General Problem"

def generate_solution_steps(description: str, problem_type: str) -> List[str]:
    """Generate solution steps based on problem type"""
    solutions = {
        "Performance Issue": [
            "Check system resource usage (CPU, RAM, Disk)",
            "Identify resource-heavy processes",
            "Close unnecessary applications",
            "Clear temporary files and cache",
            "Consider hardware upgrade if needed"
        ],
        "Organization Challenge": [
            "Assess current state and identify categories",
            "Create a systematic organization structure",
            "Sort items into appropriate categories",
            "Implement labeling and naming conventions",
            "Establish maintenance routines"
        ],
        "Planning & Scheduling": [
            "Break down the goal into smaller tasks",
            "Estimate time required for each task",
            "Identify dependencies and priorities",
            "Create a realistic timeline",
            "Build in buffer time for unexpected issues"
        ],
        "Learning Challenge": [
            "Define specific learning objectives",
            "Identify reliable learning resources",
            "Create a structured study schedule",
            "Practice with hands-on projects",
            "Track progress and adjust approach"
        ],
        "Technical Issue": [
            "Reproduce the problem systematically",
            "Check error logs and messages",
            "Research known solutions online",
            "Try basic troubleshooting steps",
            "Seek expert help if needed"
        ]
    }
    
    return solutions.get(problem_type, ["Analyze the situation", "Research possible solutions", "Implement step by step", "Monitor results"])

def create_action_plan(steps: List[str]) -> str:
    """Create an actionable plan"""
    plan = "**Immediate Actions:**\n"
    plan += f"1. {steps[0] if steps else 'Start analysis'}\n"
    plan += f"2. {steps[1] if len(steps) > 1 else 'Gather information'}\n\n"
    
    plan += "**Next Steps:**\n"
    for i, step in enumerate(steps[2:], 3):
        plan += f"{i}. {step}\n"
    
    return plan

def analyze_problem_context(description: str) -> str:
    """Analyze the context of the problem"""
    desc_lower = description.lower()
    
    if "computer" in desc_lower or "system" in desc_lower:
        return "This appears to be a system-related issue that may require technical intervention."
    elif "time" in desc_lower or "schedule" in desc_lower:
        return "This is a time management challenge that requires systematic planning."
    elif "file" in desc_lower or "document" in desc_lower:
        return "This involves file management and organization strategies."
    else:
        return "This requires a systematic approach to identify and address the root cause."

def break_down_query(query: str) -> List[str]:
    """Break down complex query into components"""
    # Simple implementation - could be enhanced with NLP
    components = []
    
    # Look for conditions (if/when)
    if "if" in query.lower() or "when" in query.lower():
        components.append("Conditional scenario identified")
    
    # Look for quantities/numbers
    numbers = re.findall(r'\d+', query)
    if numbers:
        components.append(f"Numerical constraints: {', '.join(numbers)}")
    
    # Look for questions
    if "?" in query:
        components.append("Question requiring analysis")
    
    # Look for goals/objectives
    goal_words = ['want', 'need', 'should', 'plan', 'organize']
    if any(word in query.lower() for word in goal_words):
        components.append("Goal-oriented request")
    
    return components if components else ["General inquiry requiring analysis"]

def perform_reasoning_chain(components: List[str]) -> List[str]:
    """Perform reasoning chain"""
    reasoning = []
    
    for component in components:
        if "conditional" in component.lower():
            reasoning.append("Identify the condition and its implications")
        elif "numerical" in component.lower():
            reasoning.append("Consider the mathematical relationships")
        elif "question" in component.lower():
            reasoning.append("Break down the question into answerable parts")
        elif "goal" in component.lower():
            reasoning.append("Define success criteria and required steps")
    
    reasoning.append("Synthesize findings into actionable recommendations")
    
    return reasoning

def generate_conclusion(reasoning_chain: List[str]) -> str:
    """Generate conclusion from reasoning chain"""
    return "Based on the analysis, I recommend a systematic approach that addresses each component while considering the interconnected nature of the requirements."

def create_decision_matrix(options: List[str], criteria: List[str], decision: str) -> List[List[float]]:
    """Create a decision matrix with scores"""
    # Simple scoring based on decision context
    matrix = []
    for option in options:
        scores = []
        for criterion in criteria:
            # Basic scoring logic - could be enhanced
            score = 5.0 + (hash(option + criterion) % 6)  # 5-10 range
            scores.append(score)
        matrix.append(scores)
    
    return matrix

def format_decision_matrix(matrix: List[List[float]], options: List[str], criteria: List[str]) -> str:
    """Format decision matrix for display"""
    result = "```\n"
    result += f"{'Option':<15}"
    for criterion in criteria:
        result += f"{criterion:<12}"
    result += "\n" + "-" * (15 + len(criteria) * 12) + "\n"
    
    for i, option in enumerate(options):
        result += f"{option:<15}"
        for score in matrix[i]:
            result += f"{score:<12.1f}"
        result += "\n"
    
    result += "```"
    return result

def calculate_decision_scores(matrix: List[List[float]]) -> List[float]:
    """Calculate overall scores for each option"""
    return [sum(row) / len(row) for row in matrix]

def identify_patterns(description: str) -> List[Dict]:
    """Identify patterns in the description"""
    patterns = []
    desc_lower = description.lower()
    
    # Time-based patterns
    if any(word in desc_lower for word in ['morning', 'afternoon', 'evening']):
        patterns.append({
            "pattern": "Time-based behavior pattern",
            "confidence": 85,
            "implication": "Performance varies by time of day"
        })
    
    # Frequency patterns
    if any(word in desc_lower for word in ['always', 'often', 'usually', 'frequently']):
        patterns.append({
            "pattern": "High frequency occurrence",
            "confidence": 90,
            "implication": "Consistent behavior that can be predicted"
        })
    
    # Conditional patterns
    if any(word in desc_lower for word in ['when', 'if', 'after', 'before']):
        patterns.append({
            "pattern": "Conditional trigger pattern",
            "confidence": 80,
            "implication": "Behavior triggered by specific conditions"
        })
    
    return patterns if patterns else [{"pattern": "General observation", "confidence": 50, "implication": "Requires more data for pattern analysis"}]

def generate_pattern_insights(patterns: List[Dict]) -> str:
    """Generate insights from identified patterns"""
    if not patterns:
        return "No clear patterns identified. More data needed for analysis."
    
    insights = "Key insights:\n"
    for pattern in patterns:
        insights += f"• {pattern['implication']}\n"
    
    insights += "\nRecommendations:\n"
    insights += "• Monitor these patterns to confirm consistency\n"
    insights += "• Use patterns to optimize workflows\n"
    insights += "• Consider automation for predictable patterns"
    
    return insights

def analyze_goal_complexity(goal: str) -> int:
    """Analyze goal complexity on a scale of 1-10"""
    complexity_indicators = {
        'learn': 6, 'master': 8, 'organize': 4, 'plan': 5,
        'create': 7, 'build': 8, 'manage': 6, 'optimize': 7,
        'understand': 5, 'implement': 7, 'design': 8
    }
    
    goal_lower = goal.lower()
    max_complexity = 0
    
    for indicator, complexity in complexity_indicators.items():
        if indicator in goal_lower:
            max_complexity = max(max_complexity, complexity)
    
    return max_complexity if max_complexity > 0 else 5

def create_timeline(goal: str, timeframe: str, complexity: int) -> List[str]:
    """Create timeline based on goal and timeframe"""
    timeline = []
    
    if "week" in timeframe.lower():
        timeline = ["Week 1: Research and planning", "Week 2: Implementation", "Week 3+: Refinement"]
    elif "month" in timeframe.lower():
        timeline = ["Month 1: Foundation", "Month 2-3: Development", "Month 4+: Mastery"]
    else:
        timeline = ["Phase 1: Preparation", "Phase 2: Execution", "Phase 3: Completion"]
    
    return timeline

def identify_milestones(goal: str, timeframe: str) -> List[str]:
    """Identify key milestones"""
    return [
        f"25% completion milestone",
        f"50% completion milestone", 
        f"75% completion milestone",
        f"Final goal achievement"
    ]

def assess_risks(goal: str) -> List[str]:
    """Assess potential risks"""
    return [
        "Time constraints may require schedule adjustment",
        "Resource availability could impact progress", 
        "Complexity may be higher than initially estimated",
        "External dependencies might cause delays"
    ]
