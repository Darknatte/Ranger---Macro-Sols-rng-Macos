import requests
import json
from datetime import datetime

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



class DiscordWebhook:
    def __init__(self, webhook_url, settings=None):
        self.webhook_url = webhook_url
        self.settings = settings or {
            "send_biome_png": True
        }

    def send_message(self, content=None, embed=None, username=None, avatar_url=None):
        if not self.webhook_url:
            print("[Webhook] No webhook URL configured")
            return False

        payload = {}

        if content:
            payload["content"] = content

        if embed:
            payload["embeds"] = [embed]

        if username:
            payload["username"] = username

        if avatar_url:
            payload["avatar_url"] = avatar_url

        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )

            if response.status_code in (200, 204):
                print("[Webhook] Message sent successfully")
                return True
            else:
                print(f"[Webhook] Failed: {response.status_code}")
                return False

        except requests.exceptions.RequestException as e:
            print(f"[Webhook] Error: {e}")
            return False

    def send_biome_detection(
        self,
        biome,
        username=None,
        user_headshot=None,
        sharelink=None,
        biome_image_url=None,
        ping_content=None,
        from_hotkey=False
    ):
        biome_colors = {
            "Normal": 0x4ade80,
            "Windy": 0x22d3ee,
            "Snowy": 0xe0e0e0,
            "Rainy": 0x3b82f6,
            "Starfall": 0x60a5fa,
            "Null": 0x6b7280,
            "Hell": 0xef4444,
            "Corruption": 0xa855f7,
            "Glitched": 0x22c55e,
            "Dreamspace": 0xec4899,
            "Cyberspace": 0x3b82f6,
            "Heaven": 0xfbbf24,
            "Sand storm": 0xfcd34d,
            "Aurora": 0x8b5cf6,
            "Unknown": 0x6b7280
        }

        embed = {
            "title": f"{biome} Biome {'(Manual)' if from_hotkey else 'Detected'}",
            "color": biome_colors.get(biome, 0x7c7cff),
            "timestamp": datetime.utcnow().isoformat(),
            "footer": {
                "text": "Ranger V2.0.0"
            }
        }

        fields = []

        if username:
            fields.append({
                "name": "Username",
                "value": username,
                "inline": True
            })

        if sharelink:
            fields.append({
                "name": "Share Link",
                "value": f"[Click to Join]({sharelink})",
                "inline": False
            })

        if fields:
            embed["fields"] = fields

        if user_headshot:
            embed["thumbnail"] = {"url": user_headshot}

        if biome_image_url:
            embed["image"] = {"url": biome_image_url}

        return self.send_message(
            content=ping_content,
            embed=embed
        )

    def send_session_summary(self, biome_counts, runtime):
        embed = {
            "title": "Session Summary",
            "color": 0x7c7cff,
            "timestamp": datetime.utcnow().isoformat(),
            "footer": {
                "text": "Ranger Biome Detection"
            }
        }

        fields = [{
            "name": "Runtime",
            "value": runtime,
            "inline": False
        }]

        biome_text = ""
        for biome, count in biome_counts.items():
            if count > 0:
                biome_text += f"{biome}: {count}\n"

        if not biome_text:
            biome_text = "No biomes detected"

        fields.append({
            "name": "Detected Biomes",
            "value": biome_text,
            "inline": False
        })

        embed["fields"] = fields

        return self.send_message(embed=embed)

    def test_webhook(self):
        embed = {
            "title": "Webhook Test",
            "description": "Webhook connection successful",
            "color": 0x22c55e,
            "timestamp": datetime.utcnow().isoformat()
        }
        return self.send_message(embed=embed)

    def send_custom_embed(
        self,
        title,
        description=None,
        color=0x7c7cff,
        fields=None,
        thumbnail=None,
        image=None
    ):
        embed = {
            "title": title,
            "color": color,
            "timestamp": datetime.utcnow().isoformat()
        }

        if description:
            embed["description"] = description

        if fields:
            embed["fields"] = fields

        if thumbnail:
            embed["thumbnail"] = {"url": thumbnail}

        if image:
            embed["image"] = {"url": image}

        return self.send_message(embed=embed)