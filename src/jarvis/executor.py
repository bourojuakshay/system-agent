import pyautogui
import subprocess
import time
from jarvis.utils.logger import logger

class JarvisExecutor:
    def execute(self, step: dict) -> dict:
        action = step.get("action")
        params = step.get("params", {})
        logger.info(f"Executing action: {action} with params: {params}")

        try:
            if action == "open_app":
                app_name = params.get("app_name")
                if not app_name:
                    return {"status": "failed", "error": "Missing 'app_name' parameter"}
                
                # macOS specific launch command
                subprocess.Popen(["open", "-a", app_name])
            
            elif action == "type_text":
                pyautogui.write(params["text"], interval=0.05)
            
            elif action == "key_press":
                pyautogui.press(params["key"])
            
            elif action == "click":
                pyautogui.click(params["x"], params["y"])
            
            elif action == "execute_shell":
                subprocess.run(params["command"], shell=True, check=True)
            
            elif action == "wait":
                time.sleep(params.get("seconds", 1))
            
            elif action == "speak":
                return {"status": "speak", "text": params["text"]}
            
            elif action == "goal_complete":
                return {"status": "completed"}

            return {"status": "success"}
        except Exception as e:
            logger.error(f"Execution error: {e}")
            return {"status": "failed", "error": str(e)}
