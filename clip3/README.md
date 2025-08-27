# CLIP3: AI Agents SDK with OpenTelemetry

A comprehensive demonstration of modern AI agent development featuring OpenTelemetry tracing, moderation checks, tool usage, and production-ready observability patterns.

## 🎯 Project Overview

This project showcases advanced AI agent development patterns including:
- **OpenTelemetry Integration**: Distributed tracing with OTLP export
- **Content Moderation**: Pre/post-moderation with quarantine logging
- **Tool Usage**: AI agent calling external tools with traced spans
- **Observability**: Production-ready monitoring and debugging capabilities
- **Safety Features**: Comprehensive content safety and compliance checking

## ✨ Key Features

### 🔍 OpenTelemetry Tracing
- **Distributed Tracing**: Complete request flow visibility
- **OTLP Export**: Compatible with Jaeger, Zipkin, and cloud backends
- **Span Hierarchy**: Root and child spans for detailed analysis
- **Resource Attributes**: Service metadata and deployment information

### 🛡️ Content Moderation
- **Pre-moderation**: Input safety checks before processing
- **Post-moderation**: Output validation and safety assessment
- **Quarantine Logging**: Flagged content tracking and analysis
- **Configurable Safety**: Toggle moderation on/off via environment

### 🛠️ Tool Integration
- **Knowledge Base Tool**: Simulated `lookup_kb_article` function
- **Traced Tool Calls**: OpenTelemetry spans for tool execution
- **Dynamic Tool Selection**: AI-driven tool usage decisions
- **Tool Result Integration**: Seamless response generation with tool outputs

### 📊 Observability
- **Performance Monitoring**: Latency tracking and bottleneck identification
- **Error Tracking**: Comprehensive error handling and logging
- **Resource Monitoring**: Service attributes and deployment metadata
- **Debug Capabilities**: Detailed span information for troubleshooting

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key
- OTLP backend (Jaeger, Zipkin, or cloud provider)

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Environment Configuration

1. **Copy environment template**:
   ```bash
   cp .env.example .env
   ```

2. **Add your OpenAI API key**:
   ```env
   OPENAI_API_KEY=your_actual_api_key_here
   ```

3. **Configure OTLP backend** (choose one):

   **Option A: Local Jaeger**
   ```env
   OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
   OTEL_SERVICE_NAME=pluralsight-agents-demo
   ```

   **Option B: Local Zipkin**
   ```env
   OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:9411
   OTEL_SERVICE_NAME=pluralsight-agents-demo
   ```

   **Option C: Cloud Backend**
   ```env
   OTEL_EXPORTER_OTLP_ENDPOINT=https://your-backend.com:4318
   OTEL_SERVICE_NAME=pluralsight-agents-demo
   ```

### Run the Demo

```bash
python app.py
```

## 📁 Project Structure

```
clip3/
├── app.py              # Main agent demonstration script
├── requirements.txt    # Python dependencies
├── .env.example       # Environment configuration template
├── .env               # Environment variables (create this)
├── quarantine.log     # Flagged content log (generated)
└── README.md         # This file
```

## 🔍 What to Observe

### Terminal Output
The demo provides step-by-step logging of the agent workflow:
- **Agent Initialization**: OpenTelemetry setup and configuration
- **Moderation Checks**: Pre/post-moderation results
- **Tool Execution**: Knowledge base lookups and responses
- **Performance Metrics**: Timing and resource usage information

### Traces in Backend
Navigate to your OTLP backend (e.g., Jaeger UI) to observe:

#### Root Span: `agent.run`
- **Duration**: Total agent execution time
- **Attributes**: Service name, environment, version
- **Status**: Success/failure indicators

#### Child Spans:
- **`pre_moderation`**: Input safety check duration and results
- **`planning`**: AI decision-making process for tool usage
- **`tool.lookup_kb_article`**: Knowledge base lookup execution (when triggered)
- **`response_generation`**: Final response creation and formatting
- **`post_moderation`**: Output safety validation

### Quarantine Log
Check `quarantine.log` for any flagged content:
```
2024-01-15 10:30:45 - PRE_MODERATION - Flagged categories: [hate, violence]
2024-01-15 10:30:46 - POST_MODERATION - Flagged categories: [self_harm]
```

### Moderation Toggle
Control moderation behavior via environment:
```env
MODERATION_ENABLED=true   # Enable safety checks
MODERATION_ENABLED=false  # Bypass safety checks
```

## 🔧 Key Concepts Demonstrated

### 1. OpenTelemetry Integration
```python
# Initialize tracer with OTLP export
provider = TracerProvider(resource=resource)
otlp_exporter = OTLPSpanExporter()
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
trace.set_tracer_provider(provider)
```

### 2. Content Moderation
```python
# Pre-moderation check
with tracer.start_as_current_span("pre_moderation") as span:
    is_safe, reason = moderation_check(user_input, "pre_moderation")
    span.set_attribute("moderation.safe", is_safe)
```

### 3. Tool Usage with Tracing
```python
# Traced tool execution
with tracer.start_as_current_span("tool.lookup_kb_article") as span:
    span.set_attribute("tool.input", topic)
    result = lookup_kb_article(topic)
    span.set_attribute("tool.output", result)
```

### 4. Response Generation
```python
# AI response with tool integration
with tracer.start_as_current_span("response_generation") as span:
    response = generate_response(user_input, tool_results)
    span.set_attribute("response.length", len(response))
```

## 🛠️ Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP backend URL | `http://localhost:4318` |
| `OTEL_SERVICE_NAME` | Service name for traces | `pluralsight-agents-demo` |
| `MODERATION_ENABLED` | Enable/disable moderation | `true` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |

### Model Configuration
- **Default Model**: `gpt-4o-mini`
- **Temperature**: 0.7 (balanced creativity)
- **Max Tokens**: 1000 (configurable)

### Tool Configuration
The knowledge base tool includes predefined articles for:
- Python programming
- JavaScript development
- Machine learning concepts
- Docker containerization
- Kubernetes orchestration

## 🔍 Troubleshooting

### Common Issues

1. **No Traces Visible**
   - Check OTLP endpoint configuration
   - Verify network connectivity to backend
   - Ensure backend service is running
   - Check firewall settings

2. **OpenAI API Errors**
   - Verify API key is valid and has credits
   - Check API key permissions
   - Ensure proper environment variable setup

3. **Moderation Failures**
   - Review `quarantine.log` for flagged content
   - Check moderation API access
   - Verify content safety thresholds

4. **Import Errors**
   - Install dependencies: `pip install -r requirements.txt`
   - Check Python version (3.8+ required)
   - Verify virtual environment activation

### Debug Mode
Enable verbose logging:
```bash
export LOG_LEVEL=DEBUG
python app.py
```

### Trace Analysis
Use your OTLP backend UI to:
- View span hierarchies and relationships
- Analyze performance bottlenecks
- Debug error conditions
- Monitor resource usage

## 📊 Performance Monitoring

### Key Metrics
- **Agent Response Time**: Total end-to-end latency
- **Moderation Overhead**: Safety check duration
- **Tool Execution Time**: Knowledge base lookup latency
- **Token Usage**: Input/output token consumption

### Optimization Opportunities
- **Caching**: Implement response caching for repeated queries
- **Async Processing**: Parallel tool execution where possible
- **Batch Moderation**: Group multiple inputs for efficiency
- **Resource Pooling**: Reuse connections and resources

## 🔧 Development

### Adding New Tools
1. Create tool function with tracing:
   ```python
   def my_custom_tool(input_data):
       with tracer.start_as_current_span("tool.my_custom_tool") as span:
           span.set_attribute("tool.input", input_data)
           result = process_input(input_data)
           span.set_attribute("tool.output", result)
           return result
   ```

2. Register tool with agent
3. Update tool selection logic
4. Add appropriate error handling

### Extending Moderation
- Add custom safety checks
- Implement domain-specific compliance
- Create specialized quarantine handlers
- Add moderation result analytics

### Custom Observability
- Add custom metrics and attributes
- Implement business-specific spans
- Create custom exporters
- Add alerting and monitoring

## 📚 API Reference

### Core Functions
- `setup_telemetry()` - Initialize OpenTelemetry tracing
- `moderation_check(text, stage)` - Content safety validation
- `lookup_kb_article(topic)` - Knowledge base tool
- `run_agent(user_input)` - Main agent execution

### Environment Configuration
- `OTEL_EXPORTER_OTLP_ENDPOINT` - OTLP backend URL
- `OTEL_SERVICE_NAME` - Service identifier
- `MODERATION_ENABLED` - Safety check toggle
- `OPENAI_API_KEY` - OpenAI API credentials

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add comprehensive tracing
4. Include moderation checks
5. Test with various backends
6. Submit pull request

### Development Guidelines
- Always include OpenTelemetry spans for new functions
- Implement appropriate error handling
- Add content moderation where applicable
- Follow existing code patterns
- Update documentation for new features

## 📄 License

This project is for educational and demonstration purposes.

## 🙏 Acknowledgments

- OpenAI for the API and moderation capabilities
- OpenTelemetry community for excellent observability tools
- Python community for robust libraries and frameworks

---

**Built for production-ready AI agent development**

*This demo showcases enterprise-grade patterns for AI agent development with comprehensive observability, safety, and tool integration capabilities.* 