import os
import logging
from dotenv import load_dotenv
from openai import AzureOpenAI

# ======================================
# LOGGING CONFIGURATION
# ======================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | AzureChatTest | %(message)s"
)
logger = logging.getLogger("AzureChatTest")

# ======================================
# LOAD ENV VARIABLES
# ======================================
logger.info("Loading environment variables from .env file...")
load_dotenv()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
AZURE_OPENAI_KEY = os.getenv("OPENAI_API_KEY")
API_VERSION = os.getenv("API_VERSION")

# ======================================
# VALIDATION
# ======================================
if not all([AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT, AZURE_OPENAI_KEY, API_VERSION]):
    logger.critical("❌ Missing one or more required Azure OpenAI environment variables.")
    exit(1)

if not AZURE_OPENAI_ENDPOINT.startswith("http"):
    logger.warning("Endpoint missing scheme. Auto-fixing by adding https://")
    AZURE_OPENAI_ENDPOINT = "https://" + AZURE_OPENAI_ENDPOINT

logger.info("✅ Azure OpenAI configuration loaded")
logger.info(f"Endpoint: {AZURE_OPENAI_ENDPOINT}")
logger.info(f"Deployment: {AZURE_OPENAI_DEPLOYMENT}")
logger.info(f"API Version: {API_VERSION}")
logger.info(f"Key Preview: {AZURE_OPENAI_KEY[:6]}********")

# ======================================
# CREATE AZURE OPENAI CLIENT
# ======================================
try:
    client = AzureOpenAI(
        api_key=AZURE_OPENAI_KEY,
        api_version=API_VERSION,
        azure_endpoint=AZURE_OPENAI_ENDPOINT
    )

    logger.info("Sending Azure Chat Completion request (latest SDK)...")

    response = client.chat.completions.create(
        model=AZURE_OPENAI_DEPLOYMENT,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say hello and confirm Azure OpenAI is working correctly."}
        ],
        temperature=0.7,
        max_tokens=200
    )

    logger.info("✅ Azure OpenAI Chat Completion SUCCESS")
    print("\n================ MODEL RESPONSE ================\n")
    print(response.choices[0].message.content)
    print("\n================================================\n")

except Exception as e:
    logger.critical(f"🔥 Azure OpenAI SDK Error: {str(e)}")
