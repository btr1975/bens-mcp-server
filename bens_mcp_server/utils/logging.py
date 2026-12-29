"""
Logging utils
"""

import logging
from zapish_logger import console_logger


def get_application_logger() -> logging.Logger:
    """Get the application logger.

    :returns: Logging object
    """
    logger = console_logger(name="bens-mcp-server")
    logging.getLogger("fastmcp").setLevel(logging.INFO)

    return logger


def get_application_child_logger(name: str) -> logging.Logger:
    """Get the application child logger.

    :param name: The name of the logger

    :returns: Logging object
    """
    return get_application_logger().getChild(name)
