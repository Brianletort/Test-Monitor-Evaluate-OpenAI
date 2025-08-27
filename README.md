# Test-Mon-Eval-OpenAI: AI Development Projects Collection

A comprehensive collection of four distinct AI development projects showcasing different aspects of OpenAI API integration, evaluation systems, agent development, and quality control patterns.

## 🎯 Project Overview

This repository contains four independent projects, each demonstrating specific AI development patterns and use cases:

### 📁 Project Structure

```
Test-Mon-Eval-OpenAI/
├── clip1/          # OpenAI API Integration Demo
├── clip2/          # AI Evaluation System
├── clip3/          # AI Agents SDK with OpenTelemetry
├── clip4/          # LLM-as-a-Judge Evaluation System
└── README.md       # This file
```

## 🚀 Quick Navigation

| Project | Description | Tech Stack | Focus Area |
|---------|-------------|------------|------------|
| **[CLIP1](./clip1/)** | OpenAI API Integration Demo | Python, OpenAI SDK | API Integration & Performance |
| **[CLIP2](./clip2/)** | AI Evaluation System | Python, FastAPI | Automated Testing & Compliance |
| **[CLIP3](./clip3/)** | AI Agents SDK with OpenTelemetry | Python, OpenTelemetry | Observability & Safety |
| **[CLIP4](./clip4/)** | LLM-as-a-Judge Evaluation System | Next.js, TypeScript | Quality Control & UI |

## 📋 Project Details

### 🔧 CLIP1: OpenAI API Integration Demo
**Location**: `./clip1/`

A comprehensive demonstration of OpenAI's Chat Completions API capabilities featuring:
- **Structured Output Streaming**: Real-time JSON responses with schema validation
- **Function Calling**: Custom tool implementation with dynamic execution
- **File & Web Search**: Document-based Q&A with citation handling
- **Performance Analysis**: Caching, latency tracking, and token usage monitoring
- **Comprehensive Logging**: JSONL format logs for request/response tracking

**Key Features**:
- Streaming with strict JSON Schema validation
- Custom knowledge base tool integration
- Performance benchmarking and caching analysis
- Production-ready logging and error handling

**Use Cases**: API integration patterns, performance optimization, tool development

---

### 🤖 CLIP2: AI Evaluation System
**Location**: `./clip2/`

A production-ready AI evaluation framework with automated testing and compliance checking:
- **Automated Testing**: 20+ diverse test cases covering various scenarios
- **Batch Processing**: Scalable evaluation workflows for large datasets
- **Webhook Integration**: Real-time evaluation results via HTTP webhooks
- **Compliance Checking**: Safety, ethics, and PII protection validation
- **Performance Metrics**: Accuracy, tone, and compliance scoring

**Key Features**:
- Multi-dimensional evaluation (accuracy, tone, compliance)
- JUnit XML output for CI/CD integration
- HMAC-secured webhook endpoints
- Comprehensive test case library

**Use Cases**: AI model evaluation, quality assurance, compliance monitoring

---

### 🔍 CLIP3: AI Agents SDK with OpenTelemetry
**Location**: `./clip3/`

Modern AI agent development with comprehensive observability and safety features:
- **OpenTelemetry Integration**: Distributed tracing with OTLP export
- **Content Moderation**: Pre/post-moderation with quarantine logging
- **Tool Usage**: AI agent calling external tools with traced spans
- **Observability**: Production-ready monitoring and debugging capabilities
- **Safety Features**: Comprehensive content safety and compliance checking

**Key Features**:
- Complete request flow visibility with distributed tracing
- Configurable content moderation with quarantine logging
- Traced tool execution with performance monitoring
- Production-ready error handling and logging

**Use Cases**: AI agent development, observability, content safety, production monitoring

---

### 🎨 CLIP4: LLM-as-a-Judge Evaluation System
**Location**: `./clip4/`

A React-based demonstration of automated AI response evaluation using the "LLM-as-a-Judge" pattern:
- **Real-time Evaluation**: Instant scoring and feedback on AI responses
- **Multi-dimensional Assessment**: Evaluates accuracy, relevance, coherence, tone, safety, and compliance
- **Modern UI**: Built with Next.js 15, TypeScript, and Tailwind CSS
- **Configurable Models**: Easy switching between different AI models for response generation and evaluation

**Key Features**:
- LLM-as-a-Judge pattern implementation
- Real-time evaluation with detailed metrics
- Modern, responsive UI with dark mode
- Comprehensive safety and compliance checking

**Use Cases**: Content moderation, quality assurance, AI evaluation research

## 🛠️ Technology Stack

### Backend Technologies
- **Python 3.8+**: Core development language for CLIP1-3
- **OpenAI SDK**: Official Python and TypeScript SDKs
- **FastAPI**: Web framework for webhook endpoints (CLIP2)
- **OpenTelemetry**: Observability framework (CLIP3)
- **Next.js 15**: React framework with App Router (CLIP4)

### Frontend Technologies
- **React 18**: UI framework (CLIP4)
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Radix UI**: Accessible component primitives

### AI & ML
- **OpenAI API**: GPT-4o, GPT-5, and moderation APIs
- **Structured Output**: JSON schema validation
- **Function Calling**: Tool integration patterns
- **Content Moderation**: Safety and compliance checking

### DevOps & Monitoring
- **OpenTelemetry**: Distributed tracing and observability
- **JUnit XML**: CI/CD integration
- **JSONL Logging**: Structured logging formats
- **Webhook Integration**: Real-time notifications

## 🚀 Getting Started

### Prerequisites
- **Python 3.8+** (for CLIP1-3)
- **Node.js 18+** (for CLIP4)
- **OpenAI API Key** with appropriate model access
- **Git** for version control

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Test-Mon-Eval-OpenAI
   ```

2. **Choose a project to explore**:
   ```bash
   # For CLIP1 (OpenAI API Integration)
   cd clip1
   pip install -r requirements.txt
   python demo_clip1.py

   # For CLIP2 (AI Evaluation System)
   cd clip2
   pip install -r requirements.txt
   python main.py evals

   # For CLIP3 (AI Agents SDK)
   cd clip3
   pip install -r requirements.txt
   python app.py

   # For CLIP4 (LLM-as-a-Judge)
   cd clip4
   npm install
   npm run dev
   ```

3. **Configure environment variables**:
   - Copy `.env.example` to `.env` in each project
   - Add your OpenAI API key
   - Configure project-specific settings

## 📚 Learning Path

### Beginner Level
1. **Start with CLIP1**: Learn basic OpenAI API integration patterns
2. **Explore CLIP4**: Understand modern UI development with AI integration

### Intermediate Level
1. **Study CLIP2**: Learn about AI evaluation and testing methodologies
2. **Experiment with CLIP3**: Understand observability and production patterns

### Advanced Level
1. **Combine patterns**: Use evaluation systems with observability
2. **Extend functionality**: Add custom tools and evaluation criteria
3. **Production deployment**: Implement in real-world scenarios

## 🔍 Use Cases & Applications

### Content Moderation
- **CLIP2**: Automated content evaluation and compliance checking
- **CLIP3**: Real-time content safety with moderation
- **CLIP4**: LLM-as-a-Judge pattern for quality assessment

### Quality Assurance
- **CLIP1**: Performance monitoring and optimization
- **CLIP2**: Comprehensive testing and evaluation frameworks
- **CLIP4**: Real-time quality control with detailed metrics

### Production Systems
- **CLIP3**: Production-ready observability and monitoring
- **CLIP2**: Scalable evaluation workflows with webhooks
- **CLIP1**: Performance analysis and caching strategies

### Research & Development
- **CLIP4**: Evaluation methodology research
- **CLIP2**: Model comparison and benchmarking
- **CLIP3**: Tool integration and agent development

## 🤝 Contributing

We welcome contributions to any of the four projects! Please:

1. **Fork the repository**
2. **Choose a project** to contribute to
3. **Create a feature branch** for your changes
4. **Follow project-specific guidelines** (see individual README files)
5. **Test thoroughly** before submitting
6. **Submit a pull request** with comprehensive description

### Contribution Guidelines
- Follow existing code patterns and style
- Add comprehensive error handling
- Include appropriate logging and documentation
- Test with various scenarios and edge cases
- Update relevant documentation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenAI** for the powerful AI models and comprehensive APIs
- **Vercel** for the excellent Next.js framework
- **OpenTelemetry** community for observability tools
- **Python** and **JavaScript** communities for excellent libraries
- **Contributors** and testers who provided feedback


## 🔗 Related Resources

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [OpenTelemetry Documentation](https://opentelemetry.io/docs/)
- [Next.js Documentation](https://nextjs.org/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Built for the AI development community**

*This collection showcases production-ready patterns for AI development, from basic API integration to advanced evaluation and observability systems. Each project serves as a foundation for building robust, scalable AI applications.* 