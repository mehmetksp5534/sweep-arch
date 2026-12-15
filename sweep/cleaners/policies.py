
from pathlib import Path


HOME = Path.home()


CLEANUP_POLICIES = {
    "thumbnails": {
    "paths": [
        HOME / ".cache/thumbnails",
    ],
    "enabled": True,
    "description": "Thumbnail cache",
    "risk": "low",
    "reason": "Generated image thumbnails that can be recreated.",
    },

    "browser_cache": {
        "paths": [],
        "enabled": False,
        "description": "Browser cache",
        "risk": "medium",
    },

    "user_cache": {
        "paths": [],
        "enabled": False,
        "description": "General user cache",
        "risk": "high",
    },
}
