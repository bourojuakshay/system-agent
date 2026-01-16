from jarvis.config import settings
from jarvis.utils.logger import logger
from jarvis.modules.stt.whisper_stt import WhisperSTT
from jarvis.modules.tts.pyttsx3_tts import Pyttsx3TTS
from jarvis.modules.memory.semantic_memory import SemanticMemory
from jarvis.providers.llm.ollama_provider import OllamaProvider
from jarvis.modules.base import BaseSTT, BaseTTS, BaseMemory, BaseLLMProvider
from jarvis.modules.vision import VisionModule
from jarvis.executor import JarvisExecutor
import pyautogui
import os
import json

class JarvisEngine:
    def __init__(self):
        self.stt: BaseSTT = WhisperSTT()
        self.tts: BaseTTS = Pyttsx3TTS()
        self.memory: BaseMemory = SemanticMemory()
        self.llm: BaseLLMProvider = OllamaProvider()
        self.vision = VisionModule()
        self.executor = JarvisExecutor()
        self.is_running = False

    def initialize(self):
        logger.info("Initializing Jarvis Engine...")
        self.stt.initialize()
        self.tts.initialize()
        self.memory.initialize()
        self.llm.initialize()
        
        # Initialize tool settings
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.15
        
        logger.info("Jarvis Engine initialized.")

    def run(self):
        self.is_running = True
        self.tts.speak("Systems online. How can I help you?")
        
        while self.is_running:
            try:
                user_input = self.stt.listen()
                if not user_input or len(user_input) < 2:
                    continue
                
                if any(word in user_input.lower() for word in ["exit", "shutdown", "goodbye"]):
                    self.tts.speak("Shutting down. Goodbye.")
                    self.is_running = False
                    break

                self.process_goal(user_input)
                
            except KeyboardInterrupt:
                logger.info("Shutdown requested.")
                self.is_running = False
            except Exception as e:
                logger.exception("Error in main loop")
                self.tts.speak("I encountered an error. Please check the logs.")

    def process_goal(self, goal: str):
        logger.info(f"New Goal: {goal}")
        self.memory.store(f"User Goal: {goal}")
        
        attempts = 0
        completed_steps = []
        failed_steps = []

        while attempts < settings.MAX_ATTEMPTS:
            screenshot_path = self.vision.take_screenshot()
            past_context = self.memory.recall(goal)
            
            prompt = self._build_prompt(goal, completed_steps, failed_steps, screenshot_path, past_context)
            response = self.llm.query(prompt)
            
            if "error" in response:
                self.tts.speak("I'm having trouble thinking right now.")
                break

            response_text = response.get("response", "[]")
            logger.info(f"Raw LLM Response: {response_text}")

            plan = self._parse_plan(response_text)
            
            if not plan:
                logger.warning("No plan generated.")
                break

            # Process plan
            for step in plan:
                if step.get("action") == "goal_complete":
                    self.tts.speak("Goal achieved.")
                    self.memory.store(f"Goal completed: {goal}")
                    return

                result = self.executor.execute(step)
                
                if result["status"] == "success":
                    completed_steps.append(step)
                    self.memory.store(f"Successfully executed: {step.get('action')}")
                    
                    # Heuristic: For simple single-step actions like open_app, 
                    # we can assume the goal is complete if successful.
                    if step.get("action") in ["open_app", "speak"]:
                        self.tts.speak("Done.")
                        return 

                elif result["status"] == "speak":
                    self.tts.speak(result["text"])
                    completed_steps.append(step)
                else:
                    failed_steps.append(step)
                    logger.error(f"Step failed: {result.get('error')}")
                    attempts += 1
                    break # Re-plan after failure

        if attempts >= settings.MAX_ATTEMPTS:
            self.tts.speak("I've reached my maximum attempts for this goal.")

    def _build_prompt(self, goal, completed, failed, screen, context):
        return f"""
ROLE: You are JARVIS, an autonomous goal-driven AI agent.

GOAL: {goal}

CONVERSATION CONTEXT:
{context}

PROGRESS:
- Completed: {completed}
- Failed: {failed}

RULES:
- If complete, return action: "goal_complete"
- OTHERWISE, return a JSON array of NEXT atomic actions.
- IMPORTANT: For "open_app", you MUST provide "app_name" (e.g. "Safari", "Notepad", "Terminal").
- IMPORTANT: For "type_text", you MUST provide "text".
- Output ONLY a clean JSON array of actions.

EXAMPLE:
[
  {{"action": "open_app", "params": {{"app_name": "Safari"}}}}
]
"""

    def _parse_plan(self, text):
        try:
            # Clean up potential markdown formatting
            text = text.replace("```json", "").replace("```", "").strip()
            
            # Find JSON start/end
            start_bracket = text.find("[")
            start_brace = text.find("{")
            
            # Determine which comes first (object or array)
            if start_bracket != -1 and (start_brace == -1 or start_bracket < start_brace):
                start = start_bracket
                end = text.rfind("]") + 1
            elif start_brace != -1:
                start = start_brace
                end = text.rfind("}") + 1
            else:
                return []
                
            json_str = text[start:end]
            data = json.loads(json_str)
            
            # Ensure it's a list
            if isinstance(data, dict):
                return [data]
            return data
            
        except Exception as e:
            logger.error(f"Failed to parse plan: {e}")
            return []
