from langchain.tools import tool
import os
import base64
import mss
import mss.tools
from PIL import Image, ImageEnhance
import pytesseract
import requests
import json
from datetime import datetime

@tool("read_screen", return_direct=True)
def read_screen() -> str:
    """
    Takes a screenshot and provides a comprehensive description of what's on the screen.
    This includes text content, visual elements, applications, and overall screen layout.
    
    Use when user says:
    - "What's on my screen?"
    - "Read my screen"
    - "Describe what you see"
    - "Tell me what's displayed"
    """
    try:
        # Take screenshot
        screenshot_path = take_screen_capture()
        if "Error" in screenshot_path:
            return screenshot_path
        
        # Get comprehensive screen analysis
        description = analyze_screen_content(screenshot_path)
        
        return f"📺 **Screen Analysis:**\n\n{description}"
        
    except Exception as e:
        return f"Error reading screen: {str(e)}"

@tool("read_screen_text", return_direct=True)
def read_screen_text() -> str:
    """
    Extracts and reads all text visible on the current screen using OCR.
    
    Use when user specifically wants text content:
    - "Read the text on my screen"
    - "What text is displayed?"
    - "Extract text from screen"
    """
    try:
        # Take screenshot
        screenshot_path = take_screen_capture()
        if "Error" in screenshot_path:
            return screenshot_path
        
        # Extract text using OCR
        text_content = extract_text_from_image(screenshot_path)
        
        if not text_content.strip():
            return "No readable text found on the screen, sir."
        
        return f"📄 **Text on Screen:**\n\n{text_content}"
        
    except Exception as e:
        return f"Error reading screen text: {str(e)}"

@tool("analyze_screen_element", return_direct=True)
def analyze_screen_element(element_description: str) -> str:
    """
    Takes a screenshot and looks for a specific element or area described by the user.
    
    Examples:
    - "What's in the top right corner?"
    - "Describe the center of my screen"
    - "What's that button on the left?"
    """
    try:
        # Take screenshot
        screenshot_path = take_screen_capture()
        if "Error" in screenshot_path:
            return screenshot_path
        
        # Analyze specific element
        analysis = analyze_specific_element(screenshot_path, element_description)
        
        return f"🔍 **Element Analysis ({element_description}):**\n\n{analysis}"
        
    except Exception as e:
        return f"Error analyzing screen element: {str(e)}"

@tool("read_active_window", return_direct=True)
def read_active_window() -> str:
    """
    Focuses on the currently active window and describes its content.
    
    Use when user wants to know about the current application:
    - "What's in the active window?"
    - "Describe the current application"
    - "What program is open?"
    """
    try:
        # Take screenshot
        screenshot_path = take_screen_capture()
        if "Error" in screenshot_path:
            return screenshot_path
        
        # Get active window info and analyze
        window_analysis = analyze_active_window(screenshot_path)
        
        return f"🖼️ **Active Window Analysis:**\n\n{window_analysis}"
        
    except Exception as e:
        return f"Error reading active window: {str(e)}"

def take_screen_capture() -> str:
    """Helper function to capture screenshot"""
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        screenshot_path = f"temp_screen_{timestamp}.png"
        
        with mss.mss() as sct:
            monitor = sct.monitors[1]  # Main monitor
            screenshot = sct.grab(monitor)
            mss.tools.to_png(screenshot.rgb, screenshot.size, output=screenshot_path)
        
        return screenshot_path
        
    except Exception as e:
        return f"Error capturing screen: {str(e)}"

def extract_text_from_image(image_path: str) -> str:
    """Extract text using OCR with enhanced preprocessing"""
    try:
        # Open and enhance image for better OCR
        img = Image.open(image_path)
        
        # Enhance contrast and brightness
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2.0)
        
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(1.2)
        
        # Extract text
        text = pytesseract.image_to_string(img, config='--psm 6')
        
        # Clean up the extracted text
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
        
    except Exception as e:
        return f"Error extracting text: {str(e)}"

def analyze_screen_content(image_path: str) -> str:
    """Comprehensive screen analysis combining multiple techniques"""
    try:
        analysis_parts = []
        
        # 1. Extract text content
        text_content = extract_text_from_image(image_path)
        if text_content and not text_content.startswith("Error"):
            # Summarize text content
            text_lines = text_content.split('\n')
            if len(text_lines) > 10:
                analysis_parts.append(f"**Text Content:** Found {len(text_lines)} lines of text including: {', '.join(text_lines[:5])}...")
            else:
                analysis_parts.append(f"**Text Content:** {text_content[:300]}...")
        
        # 2. Get image properties
        with Image.open(image_path) as img:
            width, height = img.size
            analysis_parts.append(f"**Screen Resolution:** {width}x{height} pixels")
            
            # Analyze dominant colors (simplified)
            colors = img.getcolors(maxcolors=256*256*256)
            if colors:
                dominant_color = max(colors, key=lambda x: x[0])
                analysis_parts.append(f"**Visual Theme:** Appears to use {'dark' if sum(dominant_color[1][:3]) < 384 else 'light'} theme")
        
        # 3. Try to identify common UI elements
        ui_analysis = identify_ui_elements(text_content)
        if ui_analysis:
            analysis_parts.append(f"**UI Elements:** {ui_analysis}")
        
        # 4. Application detection
        app_detection = detect_application(text_content)
        if app_detection:
            analysis_parts.append(f"**Application:** {app_detection}")
        
        # Combine all analysis
        if analysis_parts:
            return '\n\n'.join(analysis_parts)
        else:
            return "Screen captured but unable to extract detailed information. The screen may contain mostly images or graphics."
            
    except Exception as e:
        return f"Error analyzing screen: {str(e)}"

def identify_ui_elements(text_content: str) -> str:
    """Identify common UI elements from text"""
    ui_elements = []
    text_lower = text_content.lower()
    
    # Common UI elements
    if any(word in text_lower for word in ['file', 'edit', 'view', 'help', 'tools']):
        ui_elements.append("Menu bar")
    
    if any(word in text_lower for word in ['ok', 'cancel', 'apply', 'save', 'close']):
        ui_elements.append("Dialog buttons")
    
    if any(word in text_lower for word in ['search', 'find']):
        ui_elements.append("Search functionality")
    
    if any(word in text_lower for word in ['login', 'sign in', 'password']):
        ui_elements.append("Authentication form")
    
    if any(word in text_lower for word in ['home', 'back', 'forward', 'refresh']):
        ui_elements.append("Navigation controls")
    
    return ', '.join(ui_elements) if ui_elements else ""

def detect_application(text_content: str) -> str:
    """Try to detect what application is being used"""
    text_lower = text_content.lower()
    
    # Browser detection
    if any(word in text_lower for word in ['http', 'www', 'chrome', 'firefox', 'edge', 'address bar']):
        return "Web browser"
    
    # Code editor detection
    if any(word in text_lower for word in ['def ', 'function', 'import', 'class ', 'var ', 'const ', 'if ', 'else']):
        return "Code editor or IDE"
    
    # Office applications
    if any(word in text_lower for word in ['microsoft word', 'document', 'page 1']):
        return "Word processor"
    
    if any(word in text_lower for word in ['excel', 'spreadsheet', 'cell', 'formula']):
        return "Spreadsheet application"
    
    if any(word in text_lower for word in ['powerpoint', 'slide', 'presentation']):
        return "Presentation software"
    
    # Media applications
    if any(word in text_lower for word in ['play', 'pause', 'volume', 'video', 'audio']):
        return "Media player"
    
    # File manager
    if any(word in text_lower for word in ['documents', 'downloads', 'desktop', 'folder']):
        return "File manager"
    
    # Terminal/Command prompt
    if any(word in text_lower for word in ['c:\\', '$', '>', 'command', 'terminal']):
        return "Terminal or Command prompt"
    
    return ""

def analyze_specific_element(image_path: str, element_description: str) -> str:
    """Analyze a specific element or area of the screen"""
    try:
        # For now, we'll do a text-based analysis
        # In a more advanced version, this could use computer vision to identify specific regions
        
        text_content = extract_text_from_image(image_path)
        element_lower = element_description.lower()
        
        analysis = []
        
        # Look for position-based descriptions
        if any(word in element_lower for word in ['top', 'upper']):
            lines = text_content.split('\n')
            top_content = '\n'.join(lines[:5]) if lines else "No text found"
            analysis.append(f"Top area contains: {top_content}")
        
        if any(word in element_lower for word in ['bottom', 'lower']):
            lines = text_content.split('\n')
            bottom_content = '\n'.join(lines[-5:]) if lines else "No text found"
            analysis.append(f"Bottom area contains: {bottom_content}")
        
        if any(word in element_lower for word in ['center', 'middle']):
            lines = text_content.split('\n')
            if lines:
                mid_point = len(lines) // 2
                center_content = '\n'.join(lines[mid_point-2:mid_point+3])
                analysis.append(f"Center area contains: {center_content}")
        
        # Look for specific UI elements
        if any(word in element_lower for word in ['button', 'click']):
            buttons = [line for line in text_content.split('\n') if any(btn in line.lower() for btn in ['ok', 'cancel', 'save', 'submit', 'apply', 'close'])]
            if buttons:
                analysis.append(f"Buttons found: {', '.join(buttons)}")
        
        return '\n'.join(analysis) if analysis else f"Could not identify specific information about: {element_description}"
        
    except Exception as e:
        return f"Error analyzing element: {str(e)}"

def analyze_active_window(image_path: str) -> str:
    """Analyze the active window content"""
    try:
        # Get comprehensive analysis
        full_analysis = analyze_screen_content(image_path)
        
        # Add window-specific information
        text_content = extract_text_from_image(image_path)
        
        # Try to identify window title (usually at the top)
        lines = text_content.split('\n')
        potential_title = lines[0] if lines else "Unknown"
        
        window_info = f"**Window Title:** {potential_title}\n\n{full_analysis}"
        
        return window_info
        
    except Exception as e:
        return f"Error analyzing active window: {str(e)}"

def cleanup_temp_files():
    """Clean up temporary screenshot files"""
    try:
        for file in os.listdir('.'):
            if file.startswith('temp_screen_') and file.endswith('.png'):
                os.remove(file)
    except:
        pass  # Ignore cleanup errors
