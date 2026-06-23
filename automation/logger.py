import logging
import os
from datetime import datetime


def get_logger(script_name: str) -> logging.Logger:
    os.makedirs("logs/screenshots", exist_ok=True)

    logger = logging.getLogger(script_name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    log_path = f"logs/{script_name}_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
    file_handler.setFormatter(fmt)
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def save_error_screenshot(page, script_name: str) -> str:
    os.makedirs("logs/screenshots", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = f"logs/screenshots/{script_name}_{timestamp}_error.png"
    try:
        page.screenshot(path=path)
    except Exception:
        pass
    return path
