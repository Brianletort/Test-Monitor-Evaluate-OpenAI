# CLIP1: OpenAI API Integration Demo

A comprehensive demonstration of OpenAI's Chat Completions API capabilities, featuring structured output, function calling, performance analysis, and detailed logging.

## 🎯 Project Overview

This project showcases advanced OpenAI API integration patterns including:
- **Structured Output Streaming**: Real-time JSON responses with schema validation
- **Function Calling**: Custom tool implementation with dynamic execution
- **File & Web Search**: Document-based Q&A with citation handling
- **Performance Analysis**: Caching, latency tracking, and token usage monitoring
- **Comprehensive Logging**: JSONL format logs for request/response tracking

## ✨ Key Features

### 🔄 Streaming with Structured Output
- Real-time JSON response streaming with custom schemas
- Live token-by-token display with progress tracking
- Schema validation and error handling
- Confidence scoring and citation management

### 🛠️ Function Calling & Tools
- Custom `lookup_kb_article` tool implementation
- Dynamic tool execution based on AI decisions
- Multi-step conversation flow with tool outputs
- Tool result integration in responses

### 📊 Performance Analysis
- Caching roundtrip testing with latency comparison
- Token usage tracking (prompt, completion, total)
- Performance metrics with tabulated results
- A/B testing for identical requests

### 📝 Comprehensive Logging
- JSONL format logs (`logs/requests.jsonl`)
- Request/response tracking with timestamps
- Performance metrics and error states
- Structured event logging for analysis

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key with sufficient credits

### Setup
```bash
# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\Activate.ps1
# Activate (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install openai python-dotenv tabulate rich jsonschema

# Set your API key
echo "OPENAI_API_KEY=your-key-here" > .env
```

### Run the Demo
```bash
python demo_clip1.py
```

## 📁 Project Structure

```
clip1/
├── demo_clip1.py          # Main demo script with all features
├── demo_old.py           # Legacy demo version
├── data/
│   └── kb.md             # Knowledge base content for tool calls
├── logs/
│   └── requests.jsonl    # Request/response logs
├── requirements.txt      # Python dependencies
├── .env                  # API key configuration (create this)
└── README.md            # This file
```

## 🔧 API Features Demonstrated

### 1. Structured Output (`ask_typed`)
Tests JSON response format with streaming:
- Real-time token display with progress indicators
- Schema validation using JSON Schema
- Parsed output formatting with confidence scores
- Citation tracking and management

### 2. Function Calling (`answer_with_tool`)
Demonstrates tool integration:
- Custom `lookup_kb_article` tool implementation
- Dynamic tool execution based on AI decisions
- Multi-step conversation flow
- Tool result integration in final responses

### 3. File Search (`ask_with_file_search`)
Shows document-based Q&A:
- Vector store integration (simplified implementation)
- Citation handling with source attribution
- Knowledge base queries with context
- File content processing and retrieval

### 4. Web Search (`ask_with_web_search`)
Current information retrieval:
- Web search capabilities (simplified implementation)
- Real-time knowledge access
- Context-aware responses with citations
- External data integration

### 5. Performance Testing (`cached_roundtrip`)
Caching and performance analysis:
- Identical request comparison for caching effects
- Latency measurement and analysis
- Token usage tracking and optimization
- Performance metrics with detailed breakdowns

## ⚙️ Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key (required)

### Model Settings
- **Default Model**: `gpt-4o-mini`
- **Streaming**: Enabled for real-time responses
- **Temperature**: Default (0.7) for balanced creativity
- **Max Tokens**: Configurable based on use case

### Schema Configuration
The demo uses a custom schema for structured outputs:
```json
{
  "answer": "string",
  "citations": ["array of strings"],
  "confidence": "number (0-1)"
}
```

## 📊 Logging & Analytics

### Log Format
All API interactions are logged to `logs/requests.jsonl` with:
```json
{
  "event": "api_call_type",
  "question": "user question",
  "latency_ms": 1234,
  "prompt_tokens": 100,
  "completion_tokens": 200,
  "total_tokens": 300,
  "timestamp": 1234567890,
  "model": "gpt-4o-mini",
  "success": true
}
```

### Performance Insights
The demo provides detailed performance analysis:
- **Latency tracking**: Request/response timing with breakdowns
- **Token efficiency**: Input/output token counts and ratios
- **Caching effects**: Identical request comparison
- **Scalability metrics**: Resource usage patterns and trends

## 🛠️ Development

### Code Quality Features
- **Type hints**: Comprehensive type annotations throughout
- **Error handling**: Robust try/catch blocks with graceful degradation
- **Modular design**: Clean separation of concerns
- **Documentation**: Detailed docstrings and inline comments

### API Compatibility
- Uses standard `chat.completions` API
- Compatible with OpenAI Python SDK v1.75.0+
- Fallback handling for beta features
- Future-proof architecture for API updates

### Extending the Demo
To add new features:
1. Create new functions following the existing patterns
2. Add appropriate logging calls
3. Update the main demo flow
4. Test with various input scenarios

## 🔍 Troubleshooting

### Common Issues

**API Key Not Found**
```
ValueError: OPENAI_API_KEY not found in environment variables
```
**Solution**: Create `.env` file with your API key

**Import Errors**
```
ModuleNotFoundError: No module named 'openai'
```
**Solution**: Install dependencies with `pip install -r requirements.txt`

**Permission Errors**
```
PermissionError: [Errno 13] Permission denied
```
**Solution**: Check file permissions and virtual environment activation

**Schema Validation Errors**
```
jsonschema.exceptions.ValidationError
```
**Solution**: Check response format and schema compatibility

### Debug Mode
Enable verbose logging by modifying the logging configuration in the script.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

### Development Guidelines
- Follow existing code style and patterns
- Add comprehensive error handling
- Include appropriate logging
- Update documentation for new features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenAI for the API and comprehensive documentation
- Python community for excellent libraries (openai, tabulate, rich, jsonschema)
- Contributors and testers who provided feedback

---

**Built with ❤️ for the AI development community**

*This demo showcases production-ready patterns for OpenAI API integration and serves as a foundation for building robust AI applications.* 