import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DOCKER_IMAGE = "code-audit-sandbox"
    SANDBOX_TIMEOUT = 5
    MODEL_NAME = "gemini-2.5-flash"
    MAX_ITERATIONS = 3
    VERBOSE = False
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

settings = Config()