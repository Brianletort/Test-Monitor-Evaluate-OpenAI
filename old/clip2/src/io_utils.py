"""I/O utilities for file operations and pretty printing."""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, TextIO

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def safe_makedirs(path: str | Path) -> None:
    """Safely create directories, including parent directories.
    
    Args:
        path: Directory path to create
    """
    Path(path).mkdir(parents=True, exist_ok=True)


def read_jsonl(file_path: str | Path) -> List[Dict[str, Any]]:
    """Read JSONL file and return list of dictionaries.
    
    Args:
        file_path: Path to the JSONL file
        
    Returns:
        List of dictionaries from the JSONL file
        
    Raises:
        FileNotFoundError: If the file doesn't exist
        json.JSONDecodeError: If the file contains invalid JSON
    """
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if line:  # Skip empty lines
                try:
                    data.append(json.loads(line))
                except json.JSONDecodeError as e:
                    raise json.JSONDecodeError(
                        f"Invalid JSON on line {line_num}: {e.msg}", 
                        e.doc, 
                        e.pos
                    )
    return data


def write_jsonl(data: List[Dict[str, Any]], file_path: str | Path) -> None:
    """Write list of dictionaries to JSONL file.
    
    Args:
        data: List of dictionaries to write
        file_path: Path to the output JSONL file
    """
    # Ensure directory exists
    safe_makedirs(Path(file_path).parent)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + '\n')


def append_jsonl(item: Dict[str, Any], file_path: str | Path) -> None:
    """Append a single dictionary to JSONL file.
    
    Args:
        item: Dictionary to append
        file_path: Path to the JSONL file
    """
    # Ensure directory exists
    safe_makedirs(Path(file_path).parent)
    
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')


def print_results_table(results: List[Dict[str, Any]], title: str = "Evaluation Results") -> None:
    """Print results in a formatted table using rich.
    
    Args:
        results: List of result dictionaries
        title: Title for the table
    """
    if not results:
        console.print("No results to display", style="yellow")
        return
    
    # Get all unique keys from all results
    all_keys = set()
    for result in results:
        all_keys.update(result.keys())
    
    # Create table
    table = Table(title=title, show_header=True, header_style="bold magenta")
    
    # Add columns for all keys
    for key in sorted(all_keys):
        table.add_column(key, style="cyan")
    
    # Add rows
    for result in results:
        row = [str(result.get(key, "")) for key in sorted(all_keys)]
        table.add_row(*row)
    
    console.print(table)


def print_metrics_summary(metrics: Dict[str, float], title: str = "Metrics Summary") -> None:
    """Print metrics summary in a formatted panel using rich.
    
    Args:
        metrics: Dictionary of metric names to values
        title: Title for the panel
    """
    if not metrics:
        console.print("No metrics to display", style="yellow")
        return
    
    # Format metrics as text
    metrics_text = "\n".join([
        f"{key}: {value:.4f}" for key, value in sorted(metrics.items())
    ])
    
    panel = Panel(metrics_text, title=title, border_style="blue")
    console.print(panel)


def print_error(message: str, error: Exception | None = None) -> None:
    """Print error message with optional exception details.
    
    Args:
        message: Error message to display
        error: Optional exception to include details
    """
    error_text = message
    if error:
        error_text += f"\n\nDetails: {str(error)}"
    
    panel = Panel(error_text, title="Error", border_style="red")
    console.print(panel)


def print_success(message: str) -> None:
    """Print success message.
    
    Args:
        message: Success message to display
    """
    panel = Panel(message, title="Success", border_style="green")
    console.print(panel) 