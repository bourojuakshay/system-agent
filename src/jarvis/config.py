import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    # LLM Settings
    LLM_PROVIDER: str = "ollama"
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "llama3.2-vision:11b-instruct-q4_K_M"
    
    # STT Settings
    STT_MODEL: str = "base"
    SAMPLERATE: int = 16000
    AUDIO_CHANNELS: int = 1
    STT_DEVICE: Optional[int] = None
    
    # TTS Settings
    TTS_RATE: int = 150
    TTS_VOLUME: float = 1.0
    
    # Memory Settings
    MEMORY_FILE: str = "jarvis_memory.json"
    MEMORY_LIMIT: int = 100
    
    # Vision Settings
    SCREENSHOT_PATH: str = "screen.png"
    
    # Agent Settings
    MAX_ATTEMPTS: int = 5
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
