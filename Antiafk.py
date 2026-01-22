import time
import threading
import random
import platform
import sys
import subprocess

# Verify macOS
if platform.system() != "Darwin":
    print("[AntiAFK] ERROR: This module only runs on macOS")
    sys.exit(1)

# Import pynput for input control
try:
    from pynput.keyboard import Key, Controller as KeyboardController
    from pynput.mouse import Controller as MouseController
except ImportError:
    print("[AntiAFK] Installing pynput for input control...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pynput"])
    from pynput.keyboard import Key, Controller as KeyboardController
    from pynput.mouse import Controller as MouseController

try:
    import psutil
except ImportError:
    print("[AntiAFK] Installing psutil...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
    import psutil

# macOS-specific imports
try:
    from AppKit import NSWorkspace
except ImportError:
    print("[AntiAFK] Installing pyobjc for macOS window management...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyobjc-framework-Cocoa"])
    from AppKit import NSWorkspace


class AntiAFKWorker:
    def __init__(self):
        self.running = False
        self.thread = None
        self.walk_around = True
        self.jump = True
        self.spin = False  
        self.chat_messages = False
        self.only_in_roblox = True
        self.action_interval = 45
        self.max_idle_time = 300
        self.custom_messages = []
        self.last_action_time = time.time()
        
        # Initialize input controllers
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        
        print(f"[AntiAFK] Initialized for macOS")
        
    def find_roblox_windows(self, include_hidden=True):
        """Find Roblox windows on macOS"""
        roblox_windows = []
        try:
            workspace = NSWorkspace.sharedWorkspace()
            running_apps = workspace.runningApplications()
            
            for app in running_apps:
                app_name = app.localizedName()
                if app_name and "roblox" in app_name.lower():
                    roblox_windows.append(app_name)
        except Exception as e:
            print(f"[AntiAFK] Error finding Roblox: {e}")
        
        return roblox_windows
    
    def is_roblox_focused(self):
        """Check if Roblox is the focused application on macOS"""
        try:
            workspace = NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            app_name = active_app.get('NSApplicationName', '').lower()
            is_focused = 'roblox' in app_name
            if is_focused:
                print("[AntiAFK] Roblox is focused")
            return is_focused
        except Exception as e:
            print(f"[AntiAFK] Error checking focused app: {e}")
            return False
    
    def _press_key(self, key_char):
        """Press a key using pynput"""
        try:
            self.keyboard.press(key_char)
            time.sleep(random.uniform(0.05, 0.1))
            self.keyboard.release(key_char)
        except Exception as e:
            print(f"[AntiAFK] Error pressing key: {e}")
    
    def _type_text(self, text):
        """Type text using pynput"""
        try:
            self.keyboard.type(text)
        except Exception as e:
            print(f"[AntiAFK] Error typing text: {e}")
    
    def perform_action(self):
        if self.only_in_roblox and not self.is_roblox_focused():
            print("[AntiAFK] Skipping action - Roblox not focused")
            return
        
        print("[AntiAFK] Performing actions...")
        
        try:
            if self.walk_around:
                try:
                    keys = ['w', 's', 'a', 'd']
                    key = random.choice(keys)
                    
                    self.keyboard.press(key)
                    time.sleep(random.uniform(0.3, 0.8))
                    self.keyboard.release(key)
                    
                    print(f"[AntiAFK] ✓ Pressed {key.upper()}")
                    time.sleep(0.2)
                except Exception as e:
                    print(f"[AntiAFK] ✗ Error with walking: {type(e).__name__} - {e}")
            
            if self.spin:
                try:
                    if random.random() > 0.5:
                        x_offset = random.randint(-100, 100)
                        y_offset = random.randint(-50, 50)
                        
                        current_pos = self.mouse.position
                        new_x = current_pos[0] + x_offset
                        new_y = current_pos[1] + y_offset
                        self.mouse.position = (new_x, new_y)
                        
                        print("[AntiAFK] ✓ Mouse movement")
                        time.sleep(0.2)
                except Exception as e:
                    print(f"[AntiAFK] ✗ Error spinning: {type(e).__name__} - {e}")
            
            if self.jump:
                try:
                    if random.random() > 0.5:
                        self._press_key(Key.space)
                        print("[AntiAFK] ✓ Jumped")
                        time.sleep(0.2)
                except Exception as e:
                    print(f"[AntiAFK] ✗ Error jumping: {type(e).__name__} - {e}")
            
            if self.chat_messages and self.custom_messages:
                try:
                    if random.random() > 0.8:
                        message = random.choice(self.custom_messages)
                        
                        self._press_key('/')
                        time.sleep(0.3)
                        self._type_text(message)
                        time.sleep(0.2)
                        self._press_key(Key.enter)
                        
                        print(f"[AntiAFK] ✓ Sent chat: {message}")
                        time.sleep(0.5)
                except Exception as e:
                    print(f"[AntiAFK] ✗ Error sending chat: {type(e).__name__} - {e}")
            
            self.last_action_time = time.time()
            
        except Exception as e:
            print(f"[AntiAFK] ✗ Error performing action: {type(e).__name__} - {e}")
    
    def run(self):
        while self.running:
            try:
                self.perform_action()
                
                print(f"[AntiAFK] Waiting {self.action_interval}s until next action...")
                
                for _ in range(self.action_interval):
                    if not self.running:
                        break
                    time.sleep(1)
                
            except Exception as e:
                print(f"[AntiAFK] ✗ Unexpected error in main loop: {type(e).__name__} - {e}")
                time.sleep(5)
        
        print("[AntiAFK] Loop ended")
    
    def start(self):
        if self.running:
            print("[AntiAFK] ⚠ Already running, skipping start")
            return {"success": False, "error": "Already running"}
        
        try:
            self.running = True
            self.thread = threading.Thread(target=self.run, daemon=True, name="AntiAFK-Worker")
            self.thread.start()
            print("[AntiAFK] ✓ Successfully started thread")
            return {"success": True}
        except Exception as e:
            self.running = False
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[AntiAFK] ✗ Failed to start: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def stop(self):
        if not self.running:
            print("[AntiAFK] ⚠ Not running, nothing to stop")
            return {"success": False, "error": "Not running"}
        
        try:
            print("[AntiAFK] Stopping...")
            self.running = False
            if self.thread:
                self.thread.join(timeout=5)
            print("[AntiAFK] ✓ Stopped successfully")
            return {"success": True}
        except Exception as e:
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[AntiAFK] ✗ Error during stop: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def update_settings(self, settings):
        try:
            print(f"[AntiAFK] Updating settings: {settings}")
            
            self.walk_around = settings.get('walk_around', True)
            self.jump = settings.get('jump', True)
            self.spin = settings.get('spin', False)
            self.chat_messages = settings.get('chat_messages', False)
            self.only_in_roblox = settings.get('only_in_roblox', True)
            self.action_interval = settings.get('action_interval', 45)
            self.max_idle_time = settings.get('max_idle_time', 300)
            
            custom_msgs = settings.get('custom_messages', [])
            if isinstance(custom_msgs, list):
                self.custom_messages = [msg.strip() for msg in custom_msgs if msg.strip()]
            else:
                self.custom_messages = []
            
            if self.chat_messages and not self.custom_messages:
                self.custom_messages = [
                    "still here",
                    "afk for a sec",
                    "brb",
                    "nice",
                    "cool",
                    "lol"
                ]
            
            print(f"[AntiAFK] ✓ Settings updated successfully")
            print(f"  • Walk: {self.walk_around}")
            print(f"  • Jump: {self.jump}")
            print(f"  • Spin: {self.spin}")
            print(f"  • Chat: {self.chat_messages}")
            print(f"  • Interval: {self.action_interval}s")
            
            return {"success": True}
        except Exception as e:
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[AntiAFK] ✗ Error updating settings: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def is_running(self):
        return self.running