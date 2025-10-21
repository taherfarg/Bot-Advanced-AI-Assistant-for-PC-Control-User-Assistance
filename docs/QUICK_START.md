# 🚀 Quick Start Guide - Bot AI Assistant

## ✅ Fixed Issues

### **Issue 1: Unicode/Emoji Encoding Error** ✅
**Error:** `UnicodeEncodeError: 'charmap' codec can't encode character`  
**Fix:** Added UTF-8 encoding configuration to main.py and safety_system.py

### **Issue 2: Python 3.13 aifc Module** ✅
**Error:** `ModuleNotFoundError: No module named 'aifc'`  
**Fix:** Upgraded SpeechRecognition to 3.14.3+ which includes Python 3.13 compatibility packages

---

## 🎯 How to Run Bot (Choose One)

### **Option 1: Python Launcher (Recommended)**
```bash
python start_bot.py
```
✅ Cross-platform  
✅ Handles encoding automatically  
✅ Better error messages

### **Option 2: Windows Batch File**
```bash
run_bot.bat
```
Or just double-click **run_bot.bat** in File Explorer

✅ Simple for Windows users  
✅ Sets UTF-8 encoding automatically

### **Option 3: Direct Run**
```bash
python main.py
```
✅ Works now with UTF-8 fixes

---

## 📦 Required Packages (Python 3.13+)

All fixed! Requirements include:
- `SpeechRecognition==3.14.3` (with Python 3.13 support)
- `standard-aifc>=3.13.0` (aifc compatibility)
- `standard-chunk>=3.13.0` (chunk compatibility)
- `audioop-lts>=0.2.2` (audioop compatibility)

**Install all dependencies:**
```bash
pip install -r requirements.txt
```

---

## 🎤 First Time Setup

### **Option 1: Interactive Wizard (Recommended for beginners)**
```bash
python tools/settings_wizard.py
```
This will guide you through:
1. Microphone selection
2. Ambient noise calibration
3. Voice configuration
4. Assistant personalization

### **Option 2: Quick Start**
Just run Bot and use default settings:
```bash
python start_bot.py
```

---

## 🗣️ Using Bot

1. **Start Bot:**
   ```bash
   python start_bot.py
   ```

2. **Wait for ready message:**
   ```
   ✅ Good afternoon, Taher, sir. Bot is ready to assist you!
   🎙️ Say 'Bot' to begin...
   ```

3. **Activate Bot:**
   Say: **"Bot"**

4. **Bot responds:**
   ```
   "Yes sir?"
   ```

5. **Give your command:**
   - "Take a screenshot"
   - "What time is it?"
   - "Show my settings"
   - "List available voices"
   - "Create default profiles"

6. **Bot processes and responds!**

---

## 🎯 Quick Commands to Try

### **Settings & Configuration:**
```
"Show my settings"
"List available voices"
"Create default profiles"
"Backup my settings"
```

### **Safety & Monitoring:**
```
"Show safety status"
"Show operation logs"
"Enable safe mode"
```

### **System Control:**
```
"What's the system information?"
"Open calculator"
"Take a screenshot"
```

### **Voice Customization:**
```
"Test my voice"
"Show voice tutorial"
"Load work profile"
```

---

## ⚙️ Configuration Files

After first run, these files will be created:
- `bot_config.json` - Your settings
- `safety_config.json` - Safety settings
- `operations_log.json` - Operation history
- `config_backups/` - Configuration backups
- `config_profiles/` - Saved profiles

---

## 🔧 Troubleshooting

### **If emojis don't display:**
Use the launcher scripts:
```bash
python start_bot.py
```
or
```bash
run_bot.bat
```

### **If microphone isn't detected:**
Run the calibration wizard:
```bash
python tools/settings_wizard.py
```

### **If Python 3.13 compatibility issues:**
Make sure you ran:
```bash
pip install -r requirements.txt
```

### **If Bot doesn't hear you:**
- Increase microphone sensitivity in Windows settings
- Run calibration wizard
- Check `pause_threshold` setting (try 3.0 instead of 2.5)

---

## 📝 Python Version Compatibility

✅ **Python 3.13+** - Fully supported with compatibility packages  
✅ **Python 3.12** - Fully supported  
✅ **Python 3.11** - Fully supported  
✅ **Python 3.10** - Fully supported  

---

## 🎊 Ready to Go!

Everything is configured and fixed. Just run:

```bash
python start_bot.py
```

And say **"Bot"** to begin! 🤖✨

---

## 📚 Documentation

- **Phase 1 Features:** See `PHASE_1_COMPLETE.md`
- **Phase 2 Features:** See `PHASE2_ADVANCED_CONFIG_SUMMARY.md`
- **Full Config Guide:** See `CONFIGURATION_MANAGER_COMPLETE.md`
- **Module 1 (Safety):** See `MODULE_1_SAFETY_SUMMARY.md`
- **Module 2 (Config):** See `MODULE_2_CONFIG_SUMMARY.md`

---

**Need help?** Say: `"Bot, show voice tutorial"` or `"Bot, show my settings"`

