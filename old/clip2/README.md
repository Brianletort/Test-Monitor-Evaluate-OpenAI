# Evaluation Package

A Python package for running and managing OpenAI API evaluations with webhook support, metrics computation, and JUnit XML reporting.

## Features

- **Configuration Management**: Environment-based configuration for OpenAI API keys and webhook secrets
- **I/O Utilities**: JSONL file handling with safe directory creation and rich console output
- **JUnit Reporting**: Generate JUnit XML reports from evaluation results
- **Signature Verification**: HMAC-SHA256 webhook signature verification
- **Metrics Computation**: Pass rate calculation and statistical analysis
- **Path Management**: Centralized path management for all files and directories

## Installation

```bash
# Install the package
make install

# Install with development dependencies
make install-dev
```

## Environment Variables

Create a `.env` file or set these environment variables:

```bash
OPENAI_API_KEY=your_openai_api_key
OPENAI_PROJECT=your_openai_project_id  # Optional
WEBHOOK_SECRET=your_webhook_secret
PORT=8000  # Optional, defaults to 8000
```

## Usage

### Running Evaluations

```bash
# Run evaluations
make evals

# Submit batch evaluations
make batch
```

### Webhook Server

```bash
# Start the webhook server
make serve
```

### Webhook Setup and Testing

#### 1. Expose Local Server

To receive webhooks from OpenAI, you need to expose your local server to the internet:

**Option A: Using ngrok**
```bash
# Install ngrok
npm install -g ngrok  # or download from https://ngrok.com/

# Expose your local server
ngrok http 8000

# Copy the public URL (e.g., https://abc123.ngrok.io)
```

**Option B: Using cloudflared**
```bash
# Install cloudflared
# Download from https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/

# Expose your local server
cloudflared tunnel --url http://localhost:8000

# Copy the public URL (e.g., https://abc123.trycloudflare.com)
```

#### 2. Configure Webhook

```bash
# Get webhook setup instructions
python src/webhook_tools.py instructions --url https://your-public-url.com

# Or programmatically
python -c "
from src.webhook_tools import print_webhook_instructions
print_webhook_instructions('https://your-public-url.com')
"
```

#### 3. Test Webhook

```bash
# Send a signed test event
python src/webhook_tools.py test --event-type eval.run.succeeded

# Send an unsigned test event (development only)
python src/webhook_tools.py test --event-type batch.completed --unsigned

# Or programmatically
python -c "
from src.webhook_tools import send_signed_test_event
send_signed_test_event('eval.run.succeeded')
"
```

#### 4. View Results

- Check `logs/webhooks.jsonl` for received events
- View `reports/last_webhook.html` for HTML reports
- Visit `http://localhost:8000/last-webhook` for the latest event

### Code Formatting

```bash
# Format code with ruff and black
make fmt

# Run linting checks
make lint

# Run type checking
make typecheck
```

## Package Structure

```
src/
├── __init__.py          # Package initialization
├── config.py            # Configuration management
├── io_utils.py          # I/O utilities and rich printing
├── junit_report.py      # JUnit XML report generation
├── signing.py           # HMAC-SHA256 signature verification
├── metrics.py           # Metrics computation and analysis
└── paths.py             # Centralized path management
```

## API Reference

### Configuration (`src.config`)

- `client`: OpenAI client instance
- `get_openai_api_key()`: Get API key from environment
- `get_webhook_secret()`: Get webhook secret from environment
- `get_port()`: Get server port from environment

### I/O Utilities (`src.io_utils`)

- `read_jsonl(file_path)`: Read JSONL file
- `write_jsonl(data, file_path)`: Write data to JSONL file
- `safe_makedirs(path)`: Safely create directories
- `print_results_table(results)`: Pretty print results table
- `print_metrics_summary(metrics)`: Pretty print metrics summary

### JUnit Reporting (`src.junit_report`)

- `write_junit(results, path)`: Write JUnit XML report
- `create_junit_summary(results)`: Create summary statistics

### Signature Verification (`src.signing`)

- `verify_signature(secret, body, signature_header)`: Verify webhook signature
- `create_signature(secret, body, timestamp)`: Create signature for testing
- `is_signature_expired(signature_header, tolerance_seconds)`: Check signature age

### Metrics (`src.metrics`)

- `compute_pass_rate(items, threshold_map)`: Compute pass rates
- `compute_metric_statistics(items)`: Compute statistical summaries
- `filter_passed_items(items, threshold_map)`: Filter passing items
- `get_failing_metrics(item, threshold_map)`: Get failing metrics for item

### Paths (`src.paths`)

- `EVALS_JSONL`: Path to evaluation cases
- `LOGS_DIR`: Logs directory
- `REPORTS_DIR`: Reports directory
- `ensure_directories()`: Create required directories
- `get_eval_file(eval_name)`: Get evaluation file path
- `get_report_file(eval_name, report_type)`: Get report file path

### Webhook Tools (`src.webhook_tools`)

- `print_webhook_instructions(public_url)`: Print OpenAI dashboard setup instructions
- `send_signed_test_event(event_type, server_url)`: Send signed test event to webhook server
- `send_unsigned_test_event(event_type, server_url)`: Send unsigned test event (development)
- `create_test_event(event_type)`: Create minimal test event payload
- `list_available_events()`: List available event types for testing

## Development

```bash
# Install development dependencies
make install-dev

# Run tests
make test

# Format code
make fmt

# Run all checks
make lint && make typecheck
```

## License

MIT License 