import os
from dotenv import load_dotenv

load_dotenv()

CRM_API_BASE = os.getenv("CRM_API_BASE", "http://localhost:3000/api")
LLM_ENDPOINT = os.getenv("LLM_ENDPOINT", "http://localhost:8000/v1")