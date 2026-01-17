import time
import threading
import random
import sys
import subprocess

# macOS-specific Cocoa import for window/app detection
try:
    from AppKit import NSWorkspace
except ImportError:
    print("[AntiAFK] Installing pyobjc-framework-Cocoa...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyobjc-framework-Cocoa"])
    from AppKit import NSWorkspace

# Cross-platform input simulation
try:
    from pynput.keyboard import Key, Controller as KeyboardController
    from pynput.mouse import Controller as MouseController
except ImportError:
    print("[AntiAFK] Installing pynput...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pynput"])
    from pynput.keyboard import Key, Controller as KeyboardController
    from pynput.mouse import Controller as MouseController

try:
    import psutil
except ImportError:
    print("[AntiAFK] Installing psutil...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
    import psutil


class AntiAFKWorker:
    def __init__(self):
        self.running = False
        self.thread = None
        
        # Features
        self.walk_around = True
        self.jump = True
        self.spin = False
        self.chat_messages = False
        self.only_in_roblox = True
        
        # Timing
        self.action_interval = 45      # seconds
        self.max_idle_time = 300       # not currently used
        
        self.custom_messages = []
        
        self.last_action_time = time.time()
        
        # Input controllers
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        
        print("[AntiAFK] Initialized for macOS")

    def find_roblox_apps(self):
        """Return list of running Roblox app names"""
        workspace = NSWorkspace.sharedWorkspace()
        running_apps = workspace.runningApplications()
        
        roblox_apps = []
        for app in running_apps:
            name = app.localizedName()
            if name and "roblox" in name.lower():
                roblox_apps.append(name)
        return roblox_apps

    def is_roblox_focused(self):
        """Check if Roblox is the currently active (frontmost) application"""
        if not self.only_in_roblox:
            return True
            
        try:
            workspace = NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            app_name = active_app.get('NSApplicationName', '').lower()
            
            is_focused = 'roblox' in app_name
            
            # Optional: more verbose logging
            # if is_focused:
            #     print(f"[AntiAFK] Roblox is focused ({app_name})")
            # else:
            #     print(f"[AntiAFK] Active app: {app_name}")
                
            return is_focused
        except Exception as e:
            print(f"[AntiAFK] Error checking active app: {e}")
            return False

    def press_key(self, key):
        """Press and release a key with small random delay"""
        try:
            self.keyboard.press(key)
            time.sleep(random.uniform(0.05, 0.12))
            self.keyboard.release(key)
        except Exception as e:
            print(f"[AntiAFK] Key press error: {e}")

    def type_text(self, text):
        """Type a string (chat messages)"""
        try:
            self.keyboard.type(text)
        except Exception as e:
            print(f"[AntiAFK] Type error: {e}")

    def perform_action(self):
        if self.only_in_roblox and not self.is_roblox_focused():
            # print("[AntiAFK] Roblox not focused → skipping action")
            return

        print("[AntiAFK] Performing anti-AFK action...")

        try:
            # ── Walking ────────────────────────────────────────
            if self.walk_around:
                direction = random.choice(['w', 'a', 's', 'd'])
                self.press_key(direction)
                time.sleep(random.uniform(0.4, 1.1))
                print(f"  → moved {direction.upper()}")

            # ── Random mouse movement / spin ──────────────────
            if self.spin and random.random() > 0.4:
                dx = random.randint(-120, 120)
                dy = random.randint(-60, 60)
                current = self.mouse.position
                self.mouse.position = (current[0] + dx, current[1] + dy)
                print("  → mouse moved")
                time.sleep(0.15)

            # ── Jump ───────────────────────────────────────────
            if self.jump and random.random() > 0.5:
                self.press_key(Key.space)
                print("  → jumped")
                time.sleep(0.2)

            # ── Chat message ───────────────────────────────────
            if self.chat_messages and self.custom_messages and random.random() > 0.75:
                msg = random.choice(self.custom_messages)
                
                self.press_key('/')
                time.sleep(0.25)
                self.type_text(msg)
                time.sleep(0.18)
                self.press_key(Key.enter)
                
                print(f"  → chat: {msg}")
                time.sleep(0.4)

            self.last_action_time = time.time()

        except Exception as e:
            print(f"[AntiAFK] Action error: {type(e).__name__} - {e}")

    def run(self):
        while self.running:
            try:
                self.perform_action()
                print(f"[AntiAFK] Next action in ~{self.action_interval} seconds")
                
                # Sleep in small steps so we can stop quickly
                for _ in range(self.action_interval):
                    if not self.running:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                print(f"[AntiAFK] Main loop error: {e}")
                time.sleep(3)

        print("[AntiAFK] Stopped")

    def start(self):
        if self.running:
            print("[AntiAFK] Already running")
            return {"success": False, "error": "Already running"}
        
        self.running = True
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        print("[AntiAFK] Started")
        return {"success": True}

    def stop(self):
        if not self.running:
            print("[AntiAFK] Not running")
            return {"success": False, "error": "Not running"}
        
        print("[AntiAFK] Stopping...")
        self.running = False
        if self.thread:
            self.thread.join(timeout=6.0)
        print("[AntiAFK] Stopped")
        return {"success": True}

    def update_settings(self, settings: dict):
        try:
            self.walk_around    = settings.get('walk_around', True)
            self.jump           = settings.get('jump', True)
            self.spin           = settings.get('spin', False)
            self.chat_messages  = settings.get('chat_messages', False)
            self.only_in_roblox = settings.get('only_in_roblox', True)
            self.action_interval = int(settings.get('action_interval', 45))

            msgs = settings.get('custom_messages', [])
            if isinstance(msgs, list):
                self.custom_messages = [m.strip() for m in msgs if m.strip()]
            else:
                self.custom_messages = []

            if self.chat_messages and not self.custom_messages:
                self.custom_messages = [
                    "still here", "brb", "afk a bit", "back soon", 
                    "playing", "hi", "gg"
                ]

            print("[AntiAFK] Settings updated")
            return {"success": True}
            
        except Exception as e:
            print(f"[AntiAFK] Settings update failed: {e}")
            return {"success": False, "error": str(e)}

    def is_running(self):
        return self.running


# ── Quick test / usage example ─────────────────────────────────────
if __name__ == "__main__":
    worker = AntiAFKWorker()
    
    # Example custom settings
    worker.update_settings({
        "walk_around": True,
        "jump": True,
        "spin": True,
        "chat_messages": True,
        "only_in_roblox": True,
        "action_interval": 50,
        "custom_messages": ["Testing anti-afk", "be right back", "still alive"]
    })
    
    worker.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        worker.stop()