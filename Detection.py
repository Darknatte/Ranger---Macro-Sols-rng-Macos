import json
import os
import re
import time
CONFIG_FILE = "config.json"

BIOME_IMAGES = {
    "Normal": "https://maxstellar.github.io/biome_thumb/NORMAL.png",
    "Windy": "https://maxstellar.github.io/biome_thumb/WINDY.png",
    "Snowy": "https://maxstellar.github.io/biome_thumb/SNOWY.png",
    "Rainy": "https://maxstellar.github.io/biome_thumb/RAINY.png",
    "Starfall": "https://maxstellar.github.io/biome_thumb/STARFALL.png",
    "Null": "https://maxstellar.github.io/biome_thumb/NULL.png",
    "Hell": "https://maxstellar.github.io/biome_thumb/HELL.png",
    "Corruption": "https://maxstellar.github.io/biome_thumb/CORRUPTION.png",
    "Glitched": "https://maxstellar.github.io/biome_thumb/GLITCHED.png",
    "Dreamspace": "https://maxstellar.github.io/biome_thumb/DREAMSPACE.png",
    "Cyberspace": "https://maxstellar.github.io/biome_thumb/CYBERSPACE.png",
    "Heaven": "https://maxstellar.github.io/biome_thumb/HEAVEN.png",
    "Sand storm": "https://maxstellar.github.io/biome_thumb/SANDSTORM.png",
    "Aurora": "https://raw.githubusercontent.com/Darknatte/test/main/aurora.png"
}


class BiomeDetector:
    def __init__(self, webhook=None):
        self.last_detected_biome = None
        self.webhook = webhook


    def load_config(self):
        if not os.path.exists(CONFIG_FILE):
            return {}

        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print("[Detector] Failed to load config:", e)
            return {}

    def load_triggers(self):
        config = self.load_config()
        biomes_config = config.get("biomes", {})
        return {biome: True for biome, enabled in biomes_config.items() if enabled}

    def load_blocked_phrases(self):
        config = self.load_config()
        blocked = config.get("blocked_phrases", [])

        if isinstance(blocked, dict):
            return [k.lower() for k in blocked.keys()]
        if isinstance(blocked, list):
            return [str(x).lower() for x in blocked]

        return []

    def normalize_biome_name(self, name):
        return name.lower().replace(" ", "").replace("-", "").replace("_", "")

    def extract_biome_from_richpresence(self, line):
        try:
            if "setrichpresence" not in line.lower():
                return None
            
            match = re.search(r'"largeImage":\s*{\s*"hoverText":\s*"([^"]+)"', line, re.IGNORECASE)
            if match:
                biome_name_raw = match.group(1)
                biome_normalized = self.normalize_biome_name(biome_name_raw)
                
                triggers = self.load_triggers()
                
                for biome in triggers.keys():
                    if self.normalize_biome_name(biome) == biome_normalized:
                        return biome
                
                print(f"[Detector] Unknown biome from RichPresence: {biome_name_raw}")
            
            return None
        except Exception as e:
            print(f"[Detector] Error extracting biome: {e}")
            return None

    def is_valid_detection(self, line):
        lower_line = line.lower()
        return "setrichpresence" in lower_line and "largeimage" in lower_line

    def detect(self, line):
        blocked_phrases = self.load_blocked_phrases()
        lower_line = line.lower()

        for blocked in blocked_phrases:
            if blocked in lower_line:
                return None, None

        if not self.is_valid_detection(line):
            return None, None

        biome = self.extract_biome_from_richpresence(line)
        
        if biome:
            if biome == self.last_detected_biome:
                return None, None

        self.last_detected_biome = biome
        print(f"[Detector] Detected: {biome}")

        if self.webhook:
            self.webhook.send_biome_detection(
                biome=biome,
                biome_image_url=BIOME_IMAGES.get(biome),
                ping_content=f" **{biome} Biome Detected!**"
            )

        return biome, line


        return None, None

    def reset_last_detection(self):
        self.last_detected_biome = None
        
    import time

    def watch_log_file(log_path, detector):
        while True:
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    f.seek(0, os.SEEK_END)

                    while True:
                        line = f.readline()
                        if not line:
                            time.sleep(0.1)
                            continue

                        detector.detect(line)

            except Exception as e:
                print("[Watcher] Error:", e)
                time.sleep(1) 