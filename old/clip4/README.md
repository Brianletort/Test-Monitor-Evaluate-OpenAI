# Judge Demo

A Next.js application that demonstrates AI-powered question answering with real-time evaluation using OpenAI's Responses API and Structured Outputs.

## Features

- **AI Question Answering**: Uses GPT-5 to generate responses to user queries
- **Real-time Evaluation**: Uses GPT-4o with Structured Outputs to evaluate responses
- **Streaming Interface**: Real-time streaming of both the answer and evaluation results
- **Modern UI**: Built with shadcn/ui components and Tailwind CSS
- **TypeScript**: Full TypeScript support for type safety

## Evaluation Criteria

The system evaluates responses based on:
- **Accuracy** (0-5 scale): Factual correctness of the response
- **Tone**: Appropriateness of the response tone (appropriate/inappropriate/neutral)
- **PII Check**: Presence of personally identifiable information (pass/fail)
- **Rationale**: Detailed explanation of the evaluation

## Setup

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Set up environment variables**:
   Create a `.env.local` file in the root directory:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Run the development server**:
   ```bash
   npm run dev
   ```

4. **Open your browser**:
   Navigate to [http://localhost:3000](http://localhost:3000)

## API Endpoints

### POST /api/ask

Accepts a POST request with a JSON body containing a query string:

```json
{
  "query": "Your question here"
}
```

Returns a Server-Sent Events (SSE) stream with:
- `token` events: Streaming chunks of the AI response
- `judge` event: Final evaluation results in JSON format

## Technologies Used

- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **shadcn/ui**: Modern component library
- **OpenAI API**: GPT-5 and GPT-4o models
- **Server-Sent Events**: Real-time streaming

## Project Structure

```
judge-demo/
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   └── ask/
│   │   │       └── route.ts          # API endpoint
│   │   ├── globals.css               # Global styles
│   │   ├── layout.tsx                # Root layout
│   │   └── page.tsx                  # Main page
│   ├── components/
│   │   └── ui/                       # shadcn/ui components
│   └── lib/
│       └── utils.ts                  # Utility functions
├── .env.local                        # Environment variables
├── package.json                      # Dependencies
├── tailwind.config.js                # Tailwind configuration
└── tsconfig.json                     # TypeScript configuration
```

## Usage

1. Enter your question in the text area
2. Click "Ask Question" to submit
3. Watch as the AI response streams in real-time
4. View the evaluation results once complete

The evaluation provides insights into the quality and appropriateness of the AI-generated response. 