"""
General utility functions
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

def load_json_file(file_path: str, default: Any = None) -> Any:
    """
    Load JSON data from file
    
    Args:
        file_path: Path to JSON file
        default: Default value if file not found or invalid
        
    Returns:
        Parsed JSON data or default value
    """
    if not os.path.exists(file_path):
        return default
        
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"Error loading {file_path}: {str(e)}")
        return default

def save_json_file(file_path: str, data: Any, indent: int = 4) -> bool:
    """
    Save data to JSON file
    
    Args:
        file_path: Path to save JSON file
        data: Data to save
        indent: JSON indentation
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving {file_path}: {str(e)}")
        return False

def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime to string
    
    Args:
        dt: Datetime to format
        format_str: Format string
        
    Returns:
        Formatted datetime string
    """
    return dt.strftime(format_str)

def parse_datetime(dt_str: str, format_str: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """
    Parse string to datetime
    
    Args:
        dt_str: Datetime string
        format_str: Format string
        
    Returns:
        Parsed datetime or None if invalid
    """
    try:
        return datetime.strptime(dt_str, format_str)
    except ValueError:
        return None
