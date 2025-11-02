import logging
import json
from datetime import datetime
import os


def setup_logging():
    """Setup logging configuration"""
    
    # Create logs directory if not exists
    os.makedirs("logs", exist_ok=True)
    
    # Get logger
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # Console handler with UTF-8 encoding support
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    # Handle encoding errors gracefully on Windows
    if hasattr(console_handler.stream, 'reconfigure'):
        try:
            console_handler.stream.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass  # If reconfigure fails, continue with default
    
    # File handler with UTF-8 encoding
    file_handler = logging.FileHandler("logs/webhook.log", encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # Add handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def log_call_details(call_data: dict):
    """Log call details to JSON file"""
    try:
        logs_dir = "logs"
        os.makedirs(logs_dir, exist_ok=True)
        
        call_log_file = os.path.join(logs_dir, "calls.json")
        
        # Read existing logs
        calls = []
        if os.path.exists(call_log_file):
            with open(call_log_file, 'r') as f:
                try:
                    calls = json.load(f)
                except json.JSONDecodeError:
                    calls = []
        
        # Add new call
        call_data["logged_at"] = datetime.utcnow().isoformat()
        calls.append(call_data)
        
        # Write back
        with open(call_log_file, 'w') as f:
            json.dump(calls, f, indent=2)
            
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error logging call details: {str(e)}")


logger = setup_logging()

