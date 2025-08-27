"""Centralized path management for the evaluation package."""

from pathlib import Path

# Base directories
BASE_DIR = Path.cwd()
SRC_DIR = BASE_DIR / "src"

# Data directories
EVALS_DIR = BASE_DIR / "evals"
LOGS_DIR = BASE_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"

# Data files
EVALS_JSONL = EVALS_DIR / "cases.jsonl"
RESULTS_JSONL = EVALS_DIR / "results.jsonl"

# Report files
JUNIT_REPORT = REPORTS_DIR / "junit.xml"
METRICS_REPORT = REPORTS_DIR / "metrics.json"
SUMMARY_REPORT = REPORTS_DIR / "summary.json"

# Log files
APP_LOG = LOGS_DIR / "app.log"
ERROR_LOG = LOGS_DIR / "errors.log"

# Configuration files
CONFIG_FILE = BASE_DIR / "config.json"
THRESHOLDS_FILE = BASE_DIR / "thresholds.json"

# Webhook files
WEBHOOK_LOG = LOGS_DIR / "webhook.log"


def ensure_directories() -> None:
    """Ensure all required directories exist."""
    directories = [
        EVALS_DIR,
        LOGS_DIR,
        REPORTS_DIR,
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def get_eval_file(eval_name: str) -> Path:
    """Get path for a specific evaluation file.
    
    Args:
        eval_name: Name of the evaluation
        
    Returns:
        Path to the evaluation file
    """
    return EVALS_DIR / f"{eval_name}.jsonl"


def get_result_file(eval_name: str) -> Path:
    """Get path for a specific result file.
    
    Args:
        eval_name: Name of the evaluation
        
    Returns:
        Path to the result file
    """
    return EVALS_DIR / f"{eval_name}_results.jsonl"


def get_report_file(eval_name: str, report_type: str = "junit") -> Path:
    """Get path for a specific report file.
    
    Args:
        eval_name: Name of the evaluation
        report_type: Type of report (junit, metrics, summary)
        
    Returns:
        Path to the report file
    """
    if report_type == "junit":
        return REPORTS_DIR / f"{eval_name}_junit.xml"
    elif report_type == "metrics":
        return REPORTS_DIR / f"{eval_name}_metrics.json"
    elif report_type == "summary":
        return REPORTS_DIR / f"{eval_name}_summary.json"
    else:
        return REPORTS_DIR / f"{eval_name}_{report_type}.json"


def get_log_file(log_type: str = "app") -> Path:
    """Get path for a specific log file.
    
    Args:
        log_type: Type of log (app, error, webhook)
        
    Returns:
        Path to the log file
    """
    if log_type == "app":
        return APP_LOG
    elif log_type == "error":
        return ERROR_LOG
    elif log_type == "webhook":
        return WEBHOOK_LOG
    else:
        return LOGS_DIR / f"{log_type}.log"


def get_timestamped_file(base_path: Path, suffix: str = "") -> Path:
    """Get a timestamped version of a file path.
    
    Args:
        base_path: Base file path
        suffix: Optional suffix to add before extension
        
    Returns:
        Timestamped file path
    """
    from datetime import datetime
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = base_path.stem
    suffix = suffix
    
    if suffix:
        new_stem = f"{stem}_{suffix}_{timestamp}"
    else:
        new_stem = f"{stem}_{timestamp}"
    
    return base_path.parent / f"{new_stem}{base_path.suffix}"


# Initialize directories on import
ensure_directories() 