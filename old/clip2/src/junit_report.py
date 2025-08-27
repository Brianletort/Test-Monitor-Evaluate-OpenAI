"""JUnit XML report generation for evaluation results."""

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from .io_utils import safe_makedirs


def write_junit(results: List[Dict[str, Any]], path: str) -> None:
    """Write evaluation results as JUnit XML report.
    
    Creates a JUnit XML report where each evaluation item becomes a test case.
    Metrics are included as properties, and failures are marked for items below threshold.
    
    Args:
        results: List of evaluation result dictionaries
        path: Output path for the JUnit XML file
    """
    # Ensure directory exists
    safe_makedirs(Path(path).parent)
    
    # Create root element
    root = ET.Element("testsuites")
    root.set("name", "Evaluation Results")
    root.set("tests", str(len(results)))
    
    # Count failures
    failure_count = sum(1 for result in results if result.get("passed", True) is False)
    root.set("failures", str(failure_count))
    
    # Create testsuite element
    testsuite = ET.SubElement(root, "testsuite")
    testsuite.set("name", "Evaluation Suite")
    testsuite.set("tests", str(len(results)))
    testsuite.set("failures", str(failure_count))
    testsuite.set("timestamp", datetime.now().isoformat())
    
    for i, result in enumerate(results):
        # Create testcase element
        testcase = ET.SubElement(testsuite, "testcase")
        testcase.set("name", result.get("id", f"eval_{i}"))
        testcase.set("classname", "Evaluation")
        
        # Add properties for metrics
        properties = ET.SubElement(testcase, "properties")
        
        # Add all metrics as properties
        for key, value in result.items():
            if key not in ["id", "passed", "error"]:  # Skip non-metric fields
                prop = ET.SubElement(properties, "property")
                prop.set("name", key)
                prop.set("value", str(value))
        
        # Add failure if test didn't pass
        if result.get("passed", True) is False:
            failure = ET.SubElement(testcase, "failure")
            failure.set("message", result.get("error", "Evaluation failed"))
            failure.set("type", "EvaluationFailure")
            failure.text = result.get("error", "Evaluation did not meet threshold requirements")
        
        # Add error if there was an exception
        elif result.get("error"):
            error = ET.SubElement(testcase, "error")
            error.set("message", result.get("error"))
            error.set("type", "EvaluationError")
            error.text = result.get("error")
    
    # Create XML tree and write to file
    tree = ET.ElementTree(root)
    
    # Add XML declaration and pretty print
    xml_str = ET.tostring(root, encoding='unicode')
    xml_str = '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str
    
    # Pretty print the XML
    try:
        from xml.dom import minidom
        dom = minidom.parseString(xml_str)
        pretty_xml = dom.toprettyxml(indent="  ")
    except ImportError:
        # Fallback if minidom is not available
        pretty_xml = xml_str
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(pretty_xml)


def create_junit_summary(results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create a summary dictionary for JUnit reporting.
    
    Args:
        results: List of evaluation result dictionaries
        
    Returns:
        Summary dictionary with test statistics
    """
    total_tests = len(results)
    passed_tests = sum(1 for result in results if result.get("passed", True) is True)
    failed_tests = sum(1 for result in results if result.get("passed", True) is False)
    error_tests = sum(1 for result in results if result.get("error") and result.get("passed", True) is not False)
    
    return {
        "total": total_tests,
        "passed": passed_tests,
        "failed": failed_tests,
        "errors": error_tests,
        "skipped": 0,  # No skipped tests in evaluation context
    } 