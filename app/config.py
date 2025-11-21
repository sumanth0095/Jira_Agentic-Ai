import os
from dotenv import load_dotenv

load_dotenv()

# -----------------------------
# 🔐 API Keys
# -----------------------------

# LLM Api-Key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# Agile(SDLC) Api-Key
JIRA_API_KEY = os.getenv("JIRA_API_KEY")    

#------------------------------
# ENDPOINT
#------------------------------
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
API_VERSION = os.getenv("API_VERSION")


# -----------------------------
# 🧠 LLM Provider Settings
# -----------------------------
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  

AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_ENDPOINT")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/your-default-model")


# -----------------------------
# 🗄️ Database
# -----------------------------
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://user:password@localhost/testcases"
)
