import pyautogui
from jarvis.config import settings
from jarvis.utils.logger import logger
import os

class VisionModule:
    def take_screenshot(self) -> str:
        """Takes a screenshot and returns the absolute path."""
        path = settings.SCREENSHOT_PATH
        logger.debug(f"Taking screenshot: {path}")
        pyautogui.screenshot(path)
        return os.path.abspath(path)
