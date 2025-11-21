import logging
import os

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

# Configure logging
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

# Add console logging also
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
console_handler.setFormatter(console_formatter)

logging.getLogger().addHandler(console_handler)


def get_logger(name: str):
    """Returns a logger with the given name."""
    return logging.getLogger(name)


# Default logger for this module
logger = get_logger(__name__)
