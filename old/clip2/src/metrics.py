"""Metrics computation for evaluation results."""

from typing import Dict, List, Tuple


def compute_pass_rate(items: List[Dict], threshold_map: Dict[str, float]) -> Tuple[float, Dict[str, float]]:
    """Compute overall pass rate and per-metric pass percentages.
    
    Args:
        items: List of evaluation result dictionaries
        threshold_map: Dictionary mapping metric names to threshold values
        
    Returns:
        Tuple of (overall_pass_rate, per_metric_pass_rates)
        
    Example:
        >>> items = [
        ...     {"accuracy": 0.8, "precision": 0.9},
        ...     {"accuracy": 0.7, "precision": 0.8}
        ... ]
        >>> thresholds = {"accuracy": 0.75, "precision": 0.8}
        >>> overall, per_metric = compute_pass_rate(items, thresholds)
        >>> print(f"Overall: {overall:.2f}")
        Overall: 0.50
        >>> print(per_metric)
        {'accuracy': 0.50, 'precision': 1.00}
    """
    if not items:
        return 0.0, {}
    
    if not threshold_map:
        # If no thresholds specified, everything passes
        return 1.0, {metric: 1.0 for metric in _get_all_metrics(items)}
    
    # Initialize counters for each metric
    metric_counts = {metric: {"passed": 0, "total": 0} for metric in threshold_map}
    
    # Count passed vs total for each metric
    for item in items:
        for metric, threshold in threshold_map.items():
            if metric in item:
                metric_counts[metric]["total"] += 1
                if item[metric] >= threshold:
                    metric_counts[metric]["passed"] += 1
    
    # Calculate per-metric pass rates
    per_metric_pass_rates = {}
    for metric, counts in metric_counts.items():
        if counts["total"] > 0:
            per_metric_pass_rates[metric] = counts["passed"] / counts["total"]
        else:
            per_metric_pass_rates[metric] = 0.0
    
    # Calculate overall pass rate (average of all metrics)
    if per_metric_pass_rates:
        overall_pass_rate = sum(per_metric_pass_rates.values()) / len(per_metric_pass_rates)
    else:
        overall_pass_rate = 0.0
    
    return overall_pass_rate, per_metric_pass_rates


def _get_all_metrics(items: List[Dict]) -> set:
    """Extract all unique metric names from evaluation items.
    
    Args:
        items: List of evaluation result dictionaries
        
    Returns:
        Set of all metric names found in the items
    """
    metrics = set()
    for item in items:
        # Skip non-metric fields
        for key in item.keys():
            if key not in ["id", "passed", "error", "timestamp"]:
                metrics.add(key)
    return metrics


def compute_metric_statistics(items: List[Dict]) -> Dict[str, Dict[str, float]]:
    """Compute statistical summaries for each metric.
    
    Args:
        items: List of evaluation result dictionaries
        
    Returns:
        Dictionary mapping metric names to their statistics
        (min, max, mean, std_dev, count)
    """
    if not items:
        return {}
    
    import statistics
    
    # Get all metrics
    all_metrics = _get_all_metrics(items)
    
    # Initialize statistics for each metric
    metric_stats = {}
    
    for metric in all_metrics:
        values = []
        for item in items:
            if metric in item and isinstance(item[metric], (int, float)):
                values.append(item[metric])
        
        if values:
            metric_stats[metric] = {
                "min": min(values),
                "max": max(values),
                "mean": statistics.mean(values),
                "std_dev": statistics.stdev(values) if len(values) > 1 else 0.0,
                "count": len(values),
                "median": statistics.median(values)
            }
    
    return metric_stats


def filter_passed_items(items: List[Dict], threshold_map: Dict[str, float]) -> List[Dict]:
    """Filter items that pass all specified thresholds.
    
    Args:
        items: List of evaluation result dictionaries
        threshold_map: Dictionary mapping metric names to threshold values
        
    Returns:
        List of items that pass all thresholds
    """
    if not threshold_map:
        return items
    
    passed_items = []
    
    for item in items:
        passed = True
        for metric, threshold in threshold_map.items():
            if metric in item and item[metric] < threshold:
                passed = False
                break
        
        if passed:
            passed_items.append(item)
    
    return passed_items


def get_failing_metrics(item: Dict, threshold_map: Dict[str, float]) -> List[str]:
    """Get list of metrics that failed for a specific item.
    
    Args:
        item: Single evaluation result dictionary
        threshold_map: Dictionary mapping metric names to threshold values
        
    Returns:
        List of metric names that failed their thresholds
    """
    failing_metrics = []
    
    for metric, threshold in threshold_map.items():
        if metric in item and item[metric] < threshold:
            failing_metrics.append(metric)
    
    return failing_metrics 