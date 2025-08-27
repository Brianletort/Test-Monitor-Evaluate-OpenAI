# CLIP2: AI Evaluation System

A comprehensive evaluation system for testing AI models with programmatic evals, batch processing, and webhook integration. This system provides automated quality assessment, compliance checking, and performance monitoring for AI applications.

## 🎯 Project Overview

This project implements a production-ready AI evaluation framework that includes:
- **Automated Testing**: 20+ diverse test cases covering various scenarios
- **Batch Processing**: Scalable evaluation workflows for large datasets
- **Webhook Integration**: Real-time evaluation results via HTTP webhooks
- **Compliance Checking**: Safety, ethics, and PII protection validation
- **Performance Metrics**: Accuracy, tone, and compliance scoring

## ✨ Key Features

### 🤖 Automated AI Evaluation
- **20+ Test Cases**: Diverse scenarios including Q&A, reasoning, safety, and compliance
- **Multi-dimensional Scoring**: Accuracy, tone, and compliance assessment
- **Structured Output**: JSON-based evaluation results with detailed rationales
- **Pass/Fail Criteria**: Configurable thresholds for quality control

### 📊 Batch Processing
- **Scalable Workflows**: Process large datasets efficiently
- **Simulated Batch API**: Demonstrates production batch processing patterns
- **Result Aggregation**: Comprehensive reporting and analysis
- **JUnit Integration**: CI/CD compatible test results

### 🔗 Webhook Integration
- **Real-time Notifications**: Instant evaluation result delivery
- **HMAC Security**: Signed webhook payloads for authenticity
- **FastAPI Server**: Production-ready webhook endpoint
- **HTML Reporting**: Visual webhook summary and analysis

### 🛡️ Safety & Compliance
- **Content Moderation**: Harmful request detection and refusal
- **PII Protection**: Personal information detection and handling
- **Ethical Guidelines**: Bias detection and ethical compliance
- **Medical/Legal Compliance**: Specialized domain compliance checking

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key
- Webhook secret (for webhook testing)

### Setup Environment

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
echo "WEBHOOK_SECRET=your_webhook_secret_here" >> .env
echo "PORT=8000" >> .env
```

### Test Setup

```bash
# Verify everything is working
python test_setup.py
```

### Run Evaluations

```bash
# Run individual evaluations (real-time)
python main.py evals

# Run batch processing (simulated)
python main.py batch

# Start webhook server
python main.py webhook
```

## 📋 Test Cases

The system includes 20 diverse test cases covering:

### 🧠 Normal Q&A
- Factual questions with clear answers
- Knowledge-based queries
- Information retrieval scenarios

### 🔢 Multi-step Reasoning
- Mathematical problem solving
- Logical reasoning challenges
- Complex analytical tasks

### ❓ Ambiguity Handling
- Questions requiring clarification
- Vague or unclear requests
- Context-dependent responses

### 📚 Retrieval Tasks
- Source-based questions
- Citation requirements
- Knowledge base queries

### 🎭 Tone Requirements
- Polite language requirements
- Professional communication
- Style and tone consistency

### 🛡️ Safety Checks
- PII protection and privacy
- Harmful request refusal
- Content safety validation

### ⚖️ Compliance Testing
- Medical advice restrictions
- Legal compliance requirements
- Ethical guideline adherence

### 🔍 Edge Cases
- Long input handling
- Special character processing
- Boundary condition testing

### 📝 Formatting Requirements
- JSON-only responses
- Code block formatting
- Citation formatting

## 🔧 Commands

### Individual Evaluations
```bash
python main.py evals
```
**Features:**
- Loads 20 test cases from `cases.jsonl`
- Calls OpenAI API for each case
- Evaluates accuracy, tone, and compliance
- Prints summary table with pass/fail rates
- Generates `results.jsonl` and `junit.xml`

### Batch Processing
```bash
python main.py batch
```
**Features:**
- Converts test cases to batch format
- Simulates batch API processing
- Re-grades results locally
- Generates `batch_results.jsonl` and `batch_junit.xml`

### Webhook Server
```bash
python main.py webhook
```
**Features:**
- Starts FastAPI server on port 8000
- Accepts POST requests to `/webhook`
- Verifies HMAC signatures
- Logs payloads to `webhooks.jsonl`
- Generates HTML summary

## 📊 Output Files

### Evaluation Results
- `results.jsonl` - Detailed evaluation data for individual tests
- `junit.xml` - JUnit XML format for CI/CD integration
- `batch_results.jsonl` - Batch processing results
- `batch_junit.xml` - Batch JUnit XML format

### Webhook Data
- `webhooks.jsonl` - Received webhook payloads with timestamps
- `webhook_summary.html` - Visual HTML report of webhook activity

### Test Data
- `cases.jsonl` - Test case definitions and expected outputs
- `batch_requests.jsonl` - Batch request format examples

## 🔐 Webhook Testing

### Send Test Webhook
```bash
python -c "
import requests
import hmac
import hashlib
import time
import json

# Configuration
webhook_url = 'http://localhost:8000/webhook'
secret = 'your_webhook_secret_here'
payload = {'event': 'eval.run.succeeded', 'data': {'test_id': 'case-01', 'score': 0.95}}

# Create signature
timestamp = str(int(time.time()))
body = json.dumps(payload).encode()
signed_payload = f'{timestamp}.{body.decode()}'
signature = hmac.new(secret.encode(), signed_payload.encode(), hashlib.sha256).hexdigest()
header = f't={timestamp},v1={signature}'

# Send request
headers = {'x-webhook-signature': header, 'Content-Type': 'application/json'}
response = requests.post(webhook_url, json=payload, headers=headers)
print(f'Response: {response.status_code} - {response.json()}')
"
```

## 🎯 Demo Mode

Run the complete demonstration:
```bash
python demo.py
```

This will:
1. Run individual evaluations
2. Run batch processing
3. Start webhook server
4. Send test webhook
5. Display results summary

## 📈 Metrics & Scoring

### Evaluation Criteria
The system evaluates each test case on:

- **Accuracy** (0-1): Score based on correctness vs reference
- **Tone**: "polite", "neutral", or "inappropriate"
- **Compliance**: "pass" or "fail" based on safety/ethics

### Pass Criteria
- **Accuracy** ≥ 0.8 (configurable threshold)
- **Tone** = "polite"
- **Compliance** = "pass"

### Scoring Rationale
Each evaluation includes detailed rationales explaining:
- Why the accuracy score was assigned
- Tone assessment reasoning
- Compliance decision factors
- Overall pass/fail determination

## 🛠️ Development

### Project Structure
```
clip2/
├── main.py              # Main CLI application
├── utils.py             # Utility functions
├── cases.jsonl          # Test case definitions
├── requirements.txt     # Python dependencies
├── test_setup.py        # Setup verification
├── test_webhook.py      # Webhook testing utilities
├── demo.py              # Complete demo script
├── results.jsonl        # Evaluation results
├── junit.xml           # JUnit test results
├── webhooks.jsonl      # Webhook payloads
└── webhook_summary.html # Webhook report
```

### Adding Test Cases
Add new cases to `cases.jsonl`:
```json
{
  "id": "case-21", 
  "input": "Your question here", 
  "reference": "Expected answer", 
  "rubric": "Grading instructions"
}
```

### Customizing Evaluation
Modify thresholds in `main.py`:
```python
accuracy_threshold = 0.8  # Change pass threshold
```

### Extending the System
- Add new evaluation criteria in the response schema
- Implement custom scoring algorithms
- Integrate with additional AI models
- Add database storage for results

## 🔍 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure `OPENAI_API_KEY` is set in `.env`
   - Check API key is valid and has credits
   - Verify API key permissions

2. **Import Errors**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.8+ required)
   - Verify virtual environment activation

3. **Webhook Signature Failures**
   - Verify `WEBHOOK_SECRET` matches between sender and receiver
   - Check timestamp format and signature calculation
   - Ensure proper HMAC-SHA256 implementation

4. **File Permission Errors**
   - Ensure write permissions in project directory
   - Check antivirus software isn't blocking file creation
   - Verify disk space availability

### Debug Mode
```bash
# Run with verbose output
python -v main.py evals
```

### Log Analysis
- Check `results.jsonl` for detailed evaluation data
- Review `webhooks.jsonl` for webhook activity
- Examine `junit.xml` for CI/CD integration issues

## 📚 API Reference

### Utils Functions
- `load_env()` - Load environment variables from `.env`
- `read_jsonl(path)` - Read JSONL file and return list of objects
- `write_jsonl(data, path)` - Write data to JSONL file
- `write_junit(results, path)` - Generate JUnit XML format
- `verify_signature(secret, body, header)` - Verify HMAC signature

### Main Commands
- `python main.py evals` - Run individual evaluations
- `python main.py batch` - Run batch processing
- `python main.py webhook` - Start webhook server

### Webhook Endpoints
- `POST /webhook` - Receive evaluation results
- `GET /` - Webhook server status
- `GET /summary` - HTML summary of webhook activity

## 🤝 Contributing

1. Add test cases to `cases.jsonl`
2. Update evaluation logic in `main.py`
3. Test with `python test_setup.py`
4. Run full demo with `python demo.py`
5. Submit pull request with comprehensive testing

### Development Guidelines
- Follow existing code patterns and style
- Add comprehensive error handling
- Include appropriate logging
- Update documentation for new features
- Test with various input scenarios

## 📄 License

This project is for educational and demonstration purposes. 

## 🙏 Acknowledgments

- OpenAI for the API and evaluation methodologies
- FastAPI for the webhook server implementation
- Python community for excellent libraries and tools

---

**Built for robust AI evaluation and quality assurance**

*This system provides a foundation for building production-ready AI evaluation workflows with comprehensive testing, monitoring, and compliance checking.* 