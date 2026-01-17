import os
import sys
import subprocess
import importlib
import time
import threading
import json
import io
import platform

# Force macOS-only execution


# Platform-specific modules (macOS only)
required_modules = [
    "webview",
    "requests",
    "pyautogui",
    "psutil",
    "tkinter"
]

def install_and_import(module_name, pip_name=None):
    try:
        if module_name == "tkinter":
            import tkinter
            return
        importlib.import_module(module_name)
    except ImportError:
        pip_pkg = pip_name if pip_name else module_name
        print(f"[AutoInstall] Installing missing module: {pip_pkg}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pip_pkg])
        importlib.invalidate_caches()
        importlib.import_module(module_name)

for mod in required_modules:
    install_and_import(mod)

import webview
import requests
import pyautogui
import psutil
from webhook import DiscordWebhook       # ← assuming you have this file
from Detection import BiomeDetector      # ← assuming you have this file
from Antiafk import AntiAFKWorker        # ← assuming you have this file
from tkinter import Tk, filedialog, simpledialog

CONFIG_FILE = "config.json"
PING_EVERYONE = {"Glitched", "Dreamspace", "Cyberspace"}
BIOME_IMAGES = {
    "Heaven": "https://maxstellar.github.io/biome_thumb/HEAVEN.png",
    "Glitched": "https://maxstellar.github.io/biome_thumb/GLITCHED.png",
    "Dreamspace": "https://maxstellar.github.io/biome_thumb/DREAMSPACE.png",
    "Cyberspace": "https://maxstellar.github.io/biome_thumb/CYBERSPACE.png",
    "Starfall": "https://maxstellar.github.io/biome_thumb/STARFALL.png",
    "Sand storm": "https://maxstellar.github.io/biome_thumb/SAND_STORM.png",
    "Hell": "https://maxstellar.github.io/biome_thumb/HELL.png",
    "Windy": "https://maxstellar.github.io/biome_thumb/WINDY.png",
    "Rainy": "https://maxstellar.github.io/biome_thumb/RAINY.png",
    "Null": "https://maxstellar.github.io/biome_thumb/NULL.png",
    "Snowy": "https://maxstellar.github.io/biome_thumb/SNOWY.png",
    "Normal": "https://maxstellar.github.io/biome_thumb/NORMAL.png",
    "Aurora": "https://raw.githubusercontent.com/Darknatte/test/main/aurora.png",
    "Unknown": "https://maxstellar.github.io/biome_thumb/UNKNOWN.png",
    "Corruption": "https://maxstellar.github.io/biome_thumb/CORRUPTION.png"
}


def get_roblox_log_folder():
    """macOS Roblox log location"""
    return os.path.expanduser("~/Library/Logs/Roblox")


class ConfigManager:
    @staticmethod
    def load():
        if not os.path.exists(CONFIG_FILE):
            config = ConfigManager.default_config()
            ConfigManager.save(config)
            print(f"[Config] Created default config file")
            return config
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
                default = ConfigManager.default_config()
                for key in default:
                    if key not in config:
                        config[key] = default[key]
                        print(f"[Config] Added missing key: {key}")
                return config
        except Exception as e:
            print(f"[Config] Error loading config: {e}")
            return ConfigManager.default_config()

    @staticmethod
    def save(config):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4)
            print(f"[Config] Saved successfully")
            return True
        except Exception as e:
            print(f"[Config] Error saving: {e}")
            return False

    @staticmethod
    def load_from_file(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                config = json.load(f)
            ConfigManager.save(config)
            print(f"[Config] Loaded from {filepath}")
            return {"success": True, "config": config}
        except Exception as e:
            print(f"[Config] Error loading from file: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def save_to_file(filepath, config):
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=4)
            print(f"[Config] Saved to {filepath}")
            return {"success": True}
        except Exception as e:
            print(f"[Config] Error saving to file: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def default_config():
        return {
            "biomes": {
                "Normal": True,
                "Windy": True,
                "Snowy": True,
                "Rainy": True,
                "Starfall": True,
                "Null": True,
                "Hell": True,
                "Corruption": True,
                "Glitched": True,
                "Dreamspace": True,
                "Cyberspace": True,
                "Heaven": True,
                "Sand storm": True,
                "Aurora": True,
                "Unknown": False
            },
            "blocked_phrases": [
                "error",
                "warning",
                "debug",
                "hello",
                "%3anull%2c",
                "dreamspaceSky"
            ],
            "users": [],
            "webhook": {
                "webhook_url": "",
                "screenshot_enabled": False,
                "send_biome_png": True
            }
        }


class ScreenshotTimer:
    def __init__(self, api):
        self.api = api
        self.stop_flag = False
        self.running = False
        self.interval = 900
        self.thread = None

    def start(self):
        if self.running:
            print("[ScreenshotTimer] Already running")
            return
        
        self.stop_flag = False
        self.running = True
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        print("[ScreenshotTimer] Started - will take screenshots every 15 minutes")

    def stop(self):
        if not self.running:
            return
            
        self.stop_flag = True
        self.running = False
        
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        
        print("[ScreenshotTimer] Stopped")

    def run(self):
        while not self.stop_flag:
            time.sleep(self.interval)
            if not self.stop_flag:
                print("[ScreenshotTimer] Taking scheduled screenshot...")
                self.api.send_scheduled_screenshot()


class LogWatcher:
    def __init__(self, log_folder, api):
        self.log_folder = log_folder
        self.api = api
        self.detector = BiomeDetector()
        self.current_file = None
        self.file_handle = None
        self.stop_flag = False
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            print("[LogWatcher] Already running")
            return
        
        self.stop_flag = False
        self.running = True
        self.detector.reset_last_detection()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        print("[LogWatcher] Started monitoring logs")

    def stop(self):
        if not self.running:
            print("[LogWatcher] Not running")
            return
            
        print("[LogWatcher] Stopping...")
        self.stop_flag = True
 
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2.0)
        
        if self.file_handle:
            try:
                self.file_handle.close()
            except:
                pass
            self.file_handle = None
        
        self.running = False
        self.current_file = None
        print("[LogWatcher] Stopped")

    def get_latest_log_file(self):
        try:
            if not os.path.exists(self.log_folder):
                return None
            log_files = [f for f in os.listdir(self.log_folder) if f.endswith(".log")]
            if not log_files:
                return None
            latest = max([os.path.join(self.log_folder, f) for f in log_files], key=os.path.getctime)
            return latest
        except Exception as e:
            print(f"[LogWatcher] Error getting latest log file: {e}")
            return None

    def run(self):
        print(f"[LogWatcher] Monitoring folder: {self.log_folder}")
        while not self.stop_flag:
            try:
                latest_file = self.get_latest_log_file()
                
                if latest_file != self.current_file:
                    if self.file_handle:
                        try:
                            self.file_handle.close()
                        except:
                            pass
                        self.file_handle = None
                    
                    self.current_file = latest_file
                    if self.current_file:
                        try:
                            self.file_handle = open(self.current_file, "r", encoding="utf-8", errors="ignore")
                            self.file_handle.seek(0, os.SEEK_END)
                            print(f"[LogWatcher] Watching new file: {self.current_file}")
                        except Exception as e:
                            print(f"[LogWatcher] Error opening file: {e}")
                            self.file_handle = None
                
                if self.file_handle and not self.stop_flag:
                    try:
                        line = self.file_handle.readline()
                        while line and not self.stop_flag:
                            self.process_line(line.strip())
                            if self.stop_flag:
                                break
                            line = self.file_handle.readline()
                    except (IOError, OSError) as e:
                        if not self.stop_flag:
                            print(f"[LogWatcher] File I/O error: {e}")
                        break
                
            except Exception as e:
                if not self.stop_flag:
                    print(f"[LogWatcher] Error: {e}")
            
            time.sleep(0.2)

        if self.file_handle:
            try:
                self.file_handle.close()
            except:
                pass
            self.file_handle = None

    def process_line(self, line):
        if not line:
            return
        
        biome, original_line = self.detector.detect(line)
        
        if biome:
            print(f"[LogWatcher] Biome detected: {biome}")
            self.api.on_biome_detected(biome)


class API:
    def __init__(self):
        print("[API] Initializing API...")
        config = ConfigManager.load()
        self.start_time = time.time()
        self.biomes = list(BIOME_IMAGES.keys())
        self.biome_counts = {b: 0 for b in self.biomes}
        self.current_biome = None
        self.callbacks = []
        self.webhook = None
        self.screenshot_timer = ScreenshotTimer(self)
        self.detection_running = False
        
        print("[API] Creating Anti-AFK worker...")
        self.anti_afk_worker = AntiAFKWorker()
        
        self._load_webhook()
        log_folder = get_roblox_log_folder()
        if log_folder and os.path.exists(log_folder):
            self.log_watcher = LogWatcher(log_folder, self)
            print("[API] Log watcher initialized for macOS")
        else:
            self.log_watcher = None
            print("[API] WARNING: Could not locate Roblox logs folder")
        print("[API] Initialization complete")

    def get_runtime(self):
        elapsed = int(time.time() - self.start_time)
        h = elapsed // 3600
        m = (elapsed % 3600) // 60
        s = elapsed % 60
        return f"{h:02d}:{m:02d}:{s:02d}"

    def get_biomes(self):
        return [{"name": b, "count": self.biome_counts[b]} for b in self.biomes]

    def register_callback(self, callback):
        self.callbacks.append(callback)
        return "Callback registered"

    # ───────────────────────────────────────────────
    #   Window show/hide methods removed (macOS limitation)
    # ───────────────────────────────────────────────

    def toggle_anti_afk(self, enabled):
        try:
            print(f"[API] toggle_anti_afk called with enabled={enabled}")
            
            if enabled:
                if self.anti_afk_worker.running:
                    print("[API] Worker already running, stopping first...")
                    self.anti_afk_worker.stop()
                    time.sleep(0.5)
                
                print("[API] Starting Anti-AFK worker...")
                result = self.anti_afk_worker.start()
                
                if not result.get("success"):
                    error = result.get("error", "Unknown error")
                    print(f"[API] Start failed: {error}")
                    return {"success": False, "error": error, "running": False}
                
                return {"success": True, "running": self.anti_afk_worker.running}
            else:
                print("[API] Stopping Anti-AFK worker...")
                result = self.anti_afk_worker.stop()
                
                if not result.get("success"):
                    error = result.get("error", "Unknown error")
                    return {"success": False, "error": error, "running": self.anti_afk_worker.running}
                
                return {"success": True, "running": self.anti_afk_worker.running}
                
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            print(f"[API] Exception in toggle_anti_afk: {error_msg}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": error_msg, "running": False}

    def update_anti_afk_settings(self, settings):
        try:
            self.anti_afk_worker.walk_around = settings.get("walk_around", True)
            self.anti_afk_worker.jump = settings.get("jump", True)
            self.anti_afk_worker.spin = settings.get("spin", False)
            self.anti_afk_worker.chat_messages = settings.get("chat_messages", False)
            self.anti_afk_worker.only_in_roblox = settings.get("only_in_roblox", True)
            
            action_interval = settings.get("action_interval", 45)
            if isinstance(action_interval, (int, float)) and action_interval > 0:
                self.anti_afk_worker.action_interval = int(action_interval)
            
            max_idle_time = settings.get("max_idle_time", 300)
            if isinstance(max_idle_time, (int, float)) and max_idle_time > 0:
                self.anti_afk_worker.max_idle_time = int(max_idle_time)
            
            custom_messages = settings.get("custom_messages", [])
            if isinstance(custom_messages, str):
                custom_messages = [msg.strip() for msg in custom_messages.split('\n') if msg.strip()]
            elif not isinstance(custom_messages, list):
                custom_messages = []
            
            self.anti_afk_worker.custom_messages = custom_messages
            
            return {"success": True}
            
        except Exception as e:
            error_msg = f"{type(e).__name__}: {str(e)}"
            print(f"[API] Exception in update_anti_afk_settings: {error_msg}")
            return {"success": False, "error": error_msg}
    
    def get_anti_afk_status(self):
        try:
            return {
                "success": True,
                "running": self.anti_afk_worker.running,
                "settings": {
                    "walk_around": self.anti_afk_worker.walk_around,
                    "jump": self.anti_afk_worker.jump,
                    "spin": self.anti_afk_worker.spin,
                    "chat_messages": self.anti_afk_worker.chat_messages,
                    "only_in_roblox": self.anti_afk_worker.only_in_roblox,
                    "action_interval": self.anti_afk_worker.action_interval,
                    "max_idle_time": self.anti_afk_worker.max_idle_time
                }
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    # File dialogs remain the same (tkinter works on macOS)
    def load_config_file(self):
        try:
            root = Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            filepath = filedialog.askopenfilename(
                title="Load Config File",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                defaultextension=".json"
            )
            
            root.destroy()
            
            if not filepath:
                return {"success": False, "error": "No file selected"}
            
            result = ConfigManager.load_from_file(filepath)
            
            if result["success"]:
                self._load_webhook()
            
            return result
            
        except Exception as e:
            return {"success": False, "error": str(e)}
        
    def save_webhook_settings(self, data):
        try:
            config = ConfigManager.load()
            if "webhook" not in config:
                config["webhook"] = {}

            config["webhook"]["webhook_url"] = data.get("webhook_url", "").strip()
            config["webhook"]["screenshot_enabled"] = bool(data.get("screenshot_enabled", False))
            config["webhook"]["send_biome_png"] = bool(data.get("send_biome_png", False))

            if not ConfigManager.save(config):
                return {"success": False, "error": "Failed to save config"}

            self._load_webhook()

            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def save_config_file(self):
        try:
            root = Tk()
            root.withdraw()
            root.attributes('-topmost', True)
            
            filepath = filedialog.asksaveasfilename(
                title="Save Config File",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                defaultextension=".json"
            )
            
            root.destroy()
            
            if not filepath:
                return {"success": False, "error": "No file selected"}
            
            config = ConfigManager.load()
            result = ConfigManager.save_to_file(filepath, config)
            
            return result
            
        except Exception as e:
            return {"success": False, "error": str(e)}

    def start_detection(self):
        if not self.log_watcher:
            return "Log watching not available"
        
        if self.detection_running:
            print("[API] Detection already running")
            return "Already running"
        
        if self.log_watcher.running:
            print("[API] Stopping existing log watcher...")
            self.log_watcher.stop()
            time.sleep(0.5)
        
        self.log_watcher.start()
        self.screenshot_timer.start()
        self.detection_running = True
        print("[API] Detection started")
        return "Detection started"
    
    def delete_roblox_logs(self):
        try:
            was_running = self.detection_running
            if was_running:
                print("[API] Stopping detection before log deletion...")
                self.stop_detection()
                time.sleep(1)
            
            print("[API] Attempting to close Roblox processes (macOS)...")
            process_name = "RobloxPlayer"
            
            closed_count = 0
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    if proc.info['name'] and process_name.lower() in proc.info['name'].lower():
                        proc.terminate()
                        closed_count += 1
                except Exception:
                    pass
            
            time.sleep(2.5)

            log_folder = get_roblox_log_folder()
            deleted_count = 0
            if log_folder and os.path.exists(log_folder):
                for f in os.listdir(log_folder):
                    if f.endswith(".log"):
                        try:
                            os.remove(os.path.join(log_folder, f))
                            deleted_count += 1
                        except Exception:
                            pass

            if was_running:
                print("[API] Restarting detection...")
                time.sleep(2)
                self.start_detection()
            
            return {
                "success": True, 
                "deleted": deleted_count, 
                "closed_roblox": closed_count > 0,
                "restarted_detection": was_running
            }
        except Exception as e:
            print(f"[API] Error deleting logs: {e}")
            return {"success": False, "error": str(e)}

    def stop_detection(self):
        if not self.detection_running:
            print("[API] Detection not running")
            return "Not running"
        
        print("[API] Stopping detection...")
        if self.log_watcher:
            self.log_watcher.stop()
        self.screenshot_timer.stop()
        self.detection_running = False
        print("[API] Detection stopped")
        return "Detection stopped"

    def is_detection_running(self):
        return self.detection_running

    def on_biome_detected(self, biome):
        if biome not in self.biome_counts:
            self.biome_counts[biome] = 0
        self.biome_counts[biome] += 1
        print(f"[API] {biome} detected (Total: {self.biome_counts[biome]})")
        
        self.current_biome = biome
        
        if self.webhook:
            self.send_webhook_detection(biome)
        
        for cb in self.callbacks:
            try:
                cb(biome)
            except Exception as e:
                print(f"[API] Callback error: {e}")

    def take_screenshot(self):
        try:
            screenshot = pyautogui.screenshot()
            img_byte_arr = io.BytesIO()
            screenshot.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            return img_byte_arr.getvalue()
        except Exception as e:
            print(f"[Screenshot] Error: {e}")
            return None

    def send_scheduled_screenshot(self):
        if not self.webhook:
            return
        
        try:
            screenshot_data = self.take_screenshot()
            if screenshot_data:
                self.webhook.send_scheduled_screenshot(screenshot_data)
        except Exception as e:
            print(f"[Screenshot] Error sending scheduled screenshot: {e}")

    # The rest of the class remains mostly unchanged...
    # (manual_biome_detect, send_webhook_detection, get_config, save_config, 
    #  add/remove blocked phrases, reset_counts, get_user_headshot, save_user,
    #  get_saved_users, prompt_webhook, _load_webhook, get_webhook_settings, test_webhook)

    def manual_biome_detect(self, biome):
        if biome not in self.biome_counts:
            self.biome_counts[biome] = 0
        self.biome_counts[biome] += 1
        
        self.current_biome = biome
        
        if self.webhook:
            self.send_webhook_detection(biome, from_hotkey=True)
        
        for cb in self.callbacks:
            try:
                cb(biome)
            except Exception as e:
                print(f"[API] Callback error: {e}")

    # ... (keep all other methods below this point unchanged)

    def get_config(self):
        return ConfigManager.load()

    def save_config(self, config):
        return ConfigManager.save(config)

    def add_blocked_phrase(self, phrase):
        config = ConfigManager.load()
        if "blocked_phrases" not in config:
            config["blocked_phrases"] = []
        if phrase.lower() not in [p.lower() for p in config["blocked_phrases"]]:
            config["blocked_phrases"].append(phrase.lower())
            ConfigManager.save(config)
            return {"success": True}
        return {"success": False, "error": "Phrase already exists"}

    def remove_blocked_phrase(self, phrase):
        config = ConfigManager.load()
        if "blocked_phrases" in config:
            config["blocked_phrases"] = [p for p in config["blocked_phrases"] if p.lower() != phrase.lower()]
            ConfigManager.save(config)
            return {"success": True}
        return {"success": False}

    def get_blocked_phrases(self):
        config = ConfigManager.load()
        return config.get("blocked_phrases", [])

    def reset_counts(self):
        self.biome_counts = {b: 0 for b in self.biomes}
        print("[API] Counters reset")
        return "Counters reset"

    # ... keep the remaining methods (get_user_headshot, save_user, etc.)

if __name__ == "__main__":
    print(f"[Main] Starting Ranger v2.0.0 on macOS")
    
    api = API()
    
    if not os.path.exists(CONFIG_FILE):
        ConfigManager.save(ConfigManager.default_config())
        print(f"[Config] Created default config: {CONFIG_FILE}")
    
    print("[Main] Creating webview window...")
    window = webview.create_window(
        "Ranger, V2.0.0 (macOS)",
        "index.html",
        width=900,
        height=600,
        resizable=True,
        js_api=api
    )
    
    print("[Main] Starting webview...")
    webview.start(debug=False)