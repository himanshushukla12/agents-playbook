# Web Browser Automation Agent

An AI-powered web browser automation system with a Streamlit UI that uses SmoLAgents and vLLM for intelligent web browsing.

## Features

- 🤖 AI-powered web browsing with visual understanding
- 🎯 Navigate, search, and interact with websites automatically
- 📸 Screenshot capture and visualization
- ⚙️ Configurable vLLM endpoints
- 🎨 Interactive Streamlit interface
- 🔧 Pre-built templates for common tasks

## Prerequisites

- Python 3.8+
- vLLM server running (with a vision model like Qwen-VL)
- Chrome/Chromium browser installed

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd d:\tmp\agents
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

Or using `uv`:
```bash
uv pip install -r requirements.txt
```

## Configuration

### vLLM Setup

Before running the app, you need a vLLM server with a vision model:

```bash
# Example: Start vLLM with Qwen-VL model
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen2-VL-2B-Instruct \
  --port 8000 \
  --gpu-memory-utilization 0.9
```

Or with a different model:
```bash
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen3-VL-8B-Instruct \
  --port 8000
```

Verify the server is running:
```bash
curl http://localhost:8000/v1/models
```

## Usage

1. **Start the Streamlit app:**
```bash
streamlit run app.py
```

2. **Configure in the sidebar:**
   - Set your vLLM **API Base URL** (default: `http://localhost:8000/v1`)
   - Enter the **Model ID** being served by vLLM
   - Add **API Key** if required (leave empty otherwise)
   - Adjust **Temperature** (0.0-1.0) for response variability
   - Toggle **Headless Mode** for browser visibility
   - Set **Max Steps** for task complexity

3. **Initialize the agent:**
   - Click the **🚀 Initialize** button in the sidebar
   - Wait for confirmation message

4. **Run a task:**
   - Choose a **template** or write a custom task
   - Click **🚀 Run Task**
   - View results and screenshots

5. **Close:**
   - Click **🛑 Close** to terminate the browser session

## Example Tasks

### Wikipedia Search
```
Please navigate to https://en.wikipedia.org/wiki/Chicago 
and give me a sentence containing the word "1992" that mentions a construction accident.
```

### GitHub Trending
```
Navigate to github.com/trending and give me the name of 
the top trending repository and its stars count.
```

### Product Search
```
Navigate to https://example.com and search for "product" 
using the search function, then give me the results.
```

## Troubleshooting

### vLLM Connection Error
- Verify vLLM server is running: `curl http://localhost:8000/v1/models`
- Check API base URL in sidebar (default: `http://localhost:8000/v1`)
- Ensure firewall allows localhost connections

### Browser Initialization Fails
- Ensure Chrome/Chromium is installed
- Check system resources (RAM, CPU)
- Try disabling headless mode to debug

### Session Invalid Error
- Click **🛑 Close** then **🚀 Initialize** to restart
- Restart the Streamlit app if issues persist

### Slow Performance
- Reduce `max_steps` in sidebar
- Use smaller models (e.g., 2B instead of 8B)
- Increase vLLM GPU memory utilization

## Architecture

```
┌─────────────────┐
│  Streamlit UI   │
└────────┬────────┘
         │
    ┌────▼────────────┐
    │  SmoLAgents     │
    │  CodeAgent      │
    └────┬─────────────┘
         │
    ┌────▼────────────┐
    │  LiteLLMModel   │
    │  (OpenAI API)   │
    └────┬─────────────┘
         │
    ┌────▼────────────┐
    │  vLLM Server    │
    │  Vision Model   │
    └────┬─────────────┘
         │
    ┌────▼────────────┐
    │  Selenium       │
    │  Helium Lib     │
    │  Chrome Driver  │
    └─────────────────┘
```

## Files

- `app.py` - Main Streamlit application
- `requirements.txt` - Python dependencies
- `web_browser.ipynb` - Original Jupyter notebook with examples

## Performance Tips

- Use GPU-enabled vLLM for faster inference
- Run Streamlit on localhost for lower latency
- Use smaller vision models for quick prototyping
- Enable headless mode for production deployments

## License

This project uses open-source libraries: SmoLAgents, Streamlit, Selenium, vLLM.

## Support

For issues with:
- **vLLM**: https://github.com/vllm-project/vllm
- **SmoLAgents**: https://github.com/huggingface/smolagents
- **Streamlit**: https://docs.streamlit.io
