import time
import threading
import random
import platform
import sys
import subprocess

# Detect OS
IS_WINDOWS = platform.system() == "Windows"
IS_MAC = platform.system() == "Darwin"

# Platform-specific imports
if IS_WINDOWS:
    try:
        import win32gui
        import win32con
        import win32process
        import pydirectinput
        pydirectinput.PAUSE = 0.05
    except ImportError:
        print("[AntiAFK] Warning: Windows-specific modules not available")
        IS_WINDOWS = False

# Always import pynput for cross-platform support (or as fallback)
try:
    from pynput.keyboard import Key, Controller as KeyboardController
    from pynput.mouse import Controller as MouseController
except ImportError:
    print("[AntiAFK] Installing pynput for cross-platform input...")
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
if IS_MAC:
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
        
        # Initialize input controllers for cross-platform support
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        
        print(f"[AntiAFK] Initialized for {platform.system()}")
        
    def find_roblox_windows(self, include_hidden=True):
        """Find Roblox windows - platform specific"""
        if IS_WINDOWS:
            return self._find_roblox_windows_windows(include_hidden)
        elif IS_MAC:
            return self._find_roblox_windows_mac()
        else:
            print("[AntiAFK] Unsupported platform for window detection")
            return []
    
    def _find_roblox_windows_windows(self, include_hidden=True):
        """Windows-specific window finding"""
        roblox_windows = []

        def enum_window_callback(hwnd, windows):
            try:
                if include_hidden or win32gui.IsWindowVisible(hwnd):
                    _, process_id = win32process.GetWindowThreadProcessId(hwnd)
                    process = psutil.Process(process_id)
                    if process.name().lower() == "robloxplayerbeta.exe":
                        title = win32gui.GetWindowText(hwnd)
                        if title and "Roblox" in title and not any(x in title for x in ["MSCTFIME", "Default IME", "NVIDIA"]):
                            windows.append(hwnd)
            except psutil.NoSuchProcess as e:
                print(f"[Anti-AFK] Process no longer exists: {type(e).__name__} - {e}")
            except psutil.AccessDenied as e:
                print(f"[Anti-AFK] Access denied to process: {type(e).__name__} - {e}")
            except Exception as e:
                print(f"[Anti-AFK] Error enumerating window: {type(e).__name__} - {e}")
            return True

        win32gui.EnumWindows(enum_window_callback, roblox_windows)
        return roblox_windows
    
    def _find_roblox_windows_mac(self):
        """macOS-specific window finding"""
        roblox_windows = []
        try:
            workspace = NSWorkspace.sharedWorkspace()
            running_apps = workspace.runningApplications()
            
            for app in running_apps:
                app_name = app.localizedName()
                if app_name and "roblox" in app_name.lower():
                    roblox_windows.append(app_name)
        except Exception as e:
            print(f"[Anti-AFK] Error finding Roblox on macOS: {e}")
        
        return roblox_windows
    
    def is_roblox_focused(self):
        """Check if Roblox is the focused application - platform specific"""
        if IS_WINDOWS:
            return self._is_roblox_focused_windows()
        elif IS_MAC:
            return self._is_roblox_focused_mac()
        else:
            # On unsupported platforms, assume it's okay to proceed
            return True
    
    def _is_roblox_focused_windows(self):
        """Windows-specific focus check"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            if hwnd == 0:
                return False
            _, process_id = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(process_id)
            is_focused = process.name().lower() == "robloxplayerbeta.exe"
            if is_focused:
                print("[Anti-AFK] Roblox is focused")
            return is_focused
        except psutil.NoSuchProcess as e:
            print(f"[Anti-AFK] Process check failed - NoSuchProcess: {e}")
            return False
        except psutil.AccessDenied as e:
            print(f"[Anti-AFK] Process check failed - AccessDenied: {e}")
            return False
        except Exception as e:
            print(f"[Anti-AFK] Error checking focused window: {type(e).__name__} - {e}")
            return False
    
    def _is_roblox_focused_mac(self):
        """macOS-specific focus check"""
        try:
            workspace = NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            app_name = active_app.get('NSApplicationName', '').lower()
            is_focused = 'roblox' in app_name
            if is_focused:
                print("[Anti-AFK] Roblox is focused")
            return is_focused
        except Exception as e:
            print(f"[Anti-AFK] Error checking focused app on macOS: {e}")
            return False
    
    def _press_key_pynput(self, key_char):
        """Press a key using pynput (cross-platform)"""
        try:
            self.keyboard.press(key_char)
            time.sleep(random.uniform(0.05, 0.1))
            self.keyboard.release(key_char)
        except Exception as e:
            print(f"[Anti-AFK] Error pressing key with pynput: {e}")
    
    def _type_text_pynput(self, text):
        """Type text using pynput (cross-platform)"""
        try:
            self.keyboard.type(text)
        except Exception as e:
            print(f"[Anti-AFK] Error typing text with pynput: {e}")
    
    def perform_action(self):
        if self.only_in_roblox and not self.is_roblox_focused():
            print("[Anti-AFK] Skipping action - Roblox not focused")
            return
        
        print("[Anti-AFK] Performing actions...")
        
        try:
            if self.walk_around:
                try:
                    keys = ['w', 's', 'a', 'd']
                    key = random.choice(keys)
                    
                    if IS_WINDOWS:
                        pydirectinput.keyDown(key)
                        time.sleep(random.uniform(0.3, 0.8))
                        pydirectinput.keyUp(key)
                    else:
                        # Use pynput for macOS
                        self.keyboard.press(key)
                        time.sleep(random.uniform(0.3, 0.8))
                        self.keyboard.release(key)
                    
                    print(f"[Anti-AFK] ✓ Pressed {key.upper()}")
                    time.sleep(0.2)
                except Exception as e:
                    print(f"[Anti-AFK] ✗ Error with walking: {type(e).__name__} - {e}")
            
            if self.spin:
                try:
                    if random.random() > 0.5:
                        x_offset = random.randint(-100, 100)
                        y_offset = random.randint(-50, 50)
                        
                        if IS_WINDOWS:
                            import pyautogui
                            pyautogui.moveRel(x_offset, y_offset, duration=0.3)
                        else:
                            # Use pynput for macOS
                            current_pos = self.mouse.position
                            new_x = current_pos[0] + x_offset
                            new_y = current_pos[1] + y_offset
                            self.mouse.position = (new_x, new_y)
                        
                        print("[Anti-AFK] ✓ Mouse movement")
                        time.sleep(0.2)
                except Exception as e:
                    print(f"[Anti-AFK] ✗ Error spinning: {type(e).__name__} - {e}")
            
            if self.jump:
                try:
                    if random.random() > 0.5:
                        if IS_WINDOWS:
                            pydirectinput.press('space')
                        else:
                            # Use pynput for macOS
                            self._press_key_pynput(Key.space)
                        
                        print("[Anti-AFK] ✓ Jumped")
                        time.sleep(0.2)
                except Exception as e:
                    print(f"[Anti-AFK] ✗ Error jumping: {type(e).__name__} - {e}")
            
            if self.chat_messages and self.custom_messages:
                try:
                    if random.random() > 0.8:
                        message = random.choice(self.custom_messages)
                        
                        if IS_WINDOWS:
                            pydirectinput.press('/')
                            time.sleep(0.3)
                            pydirectinput.write(message, interval=0.05)
                            time.sleep(0.2)
                            pydirectinput.press('enter')
                        else:
                            # Use pynput for macOS
                            self._press_key_pynput('/')
                            time.sleep(0.3)
                            self._type_text_pynput(message)
                            time.sleep(0.2)
                            self._press_key_pynput(Key.enter)
                        
                        print(f"[Anti-AFK] ✓ Sent chat: {message}")
                        time.sleep(0.5)
                except Exception as e:
                    print(f"[Anti-AFK] ✗ Error sending chat: {type(e).__name__} - {e}")
            
            self.last_action_time = time.time()
            
        except Exception as e:
            print(f"[Anti-AFK] ✗ Error performing action: {type(e).__name__} - {e}")
    
    def run(self):
        while self.running:
            try:
                self.perform_action()
                
                print(f"[Anti-AFK] Waiting {self.action_interval}s until next action...")
                
                for _ in range(self.action_interval):
                    if not self.running:
                        break
                    time.sleep(1)
                
            except Exception as e:
                print(f"[Anti-AFK] ✗ Unexpected error in main loop: {type(e).__name__} - {e}")
                time.sleep(5)
        
        print("[Anti-AFK] Loop ended")
    
    def start(self):
        if self.running:
            print("[Anti-AFK] ⚠ Already running, skipping start")
            return {"success": False, "error": "Already running"}
        
        try:
            self.running = True
            self.thread = threading.Thread(target=self.run, daemon=True, name="AntiAFK-Worker")
            self.thread.start()
            print("[Anti-AFK] ✓ Successfully started thread")
            return {"success": True}
        except Exception as e:
            self.running = False
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[Anti-AFK] ✗ Failed to start: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def stop(self):
        if not self.running:
            print("[Anti-AFK] ⚠ Not running, nothing to stop")
            return {"success": False, "error": "Not running"}
        
        try:
            print("[Anti-AFK] Stopping...")
            self.running = False
            if self.thread:
                self.thread.join(timeout=5)
            print("[Anti-AFK] ✓ Stopped successfully")
            return {"success": True}
        except Exception as e:
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[Anti-AFK] ✗ Error during stop: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def update_settings(self, settings):
        try:
            print(f"[Anti-AFK] Updating settings: {settings}")
            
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
            
            print(f"[Anti-AFK] ✓ Settings updated successfully")
            print(f"  • Walk: {self.walk_around}")
            print(f"  • Jump: {self.jump}")
            print(f"  • Spin: {self.spin}")
            print(f"  • Chat: {self.chat_messages}")
            print(f"  • Interval: {self.action_interval}s")
            
            return {"success": True}
        except Exception as e:
            error_msg = f"{type(e).__name__}: {e}"
            print(f"[Anti-AFK] ✗ Error updating settings: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def is_running(self):
        return self.running