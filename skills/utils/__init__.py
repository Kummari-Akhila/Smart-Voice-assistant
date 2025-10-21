import datetime

def log(message):
    """Simple logger with timestamp."""
    now = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{now}] {message}")
