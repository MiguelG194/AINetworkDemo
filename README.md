# Linux Network Troubleshooting Agent
An AI-powered agent that investigates Linux network configurations using remote inspection tools and provides troubleshooting suggestions.

---

# Installation

1. **Navigate to the project root directory (`AgentUITest`)** and create a virtual environment *(recommended)*:

   ```bash
   python -m venv venv
   ```

2. **Activate the virtual environment:**

   **PowerShell (Windows):**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   source venv/bin/activate
   ```

3. **Install the required Python packages:**

   ```bash
   pip install -r requirements.txt
   ```

---

# Running the Application

From the project root directory (with your virtual environment activated):

```bash
python main.py
```

---

# Running Agent Evaluations

The evaluation script (`Testing/newer_eval.py`) tests the network troubleshooting agent against simulated mock hosts (`host-a` and `host-b`) without launching the GUI or connecting to real SSH VMs.

> **Important:** Always run the script from the **project root directory** using `-m` so Python resolves all imports properly:
> ```bash
> python -m Testing.newer_eval
> ```

---

## Prerequisites (API Key or Local Ollama)

This script supports **Google Gemini** and **local Ollama** models. Include the provider prefix in `--model`:

| Provider | Required Model Prefix | Requirement |
|---|---|---|
| **Ollama (Local)** | `ollama_chat/` (e.g., `ollama_chat/qwen2.5-coder:3b`) | Ollama running locally (default `http://localhost:11434`) and model pulled (`ollama pull <model>`) |
| **Google Gemini** | `gemini/` (e.g., `gemini/gemini-2.5-flash`) | `GEMINI_API_KEY` environment variable set |

### Setting up Gemini API Key

**PowerShell (Windows):**
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
```

**macOS / Linux:**
```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

### Setting up Local Ollama
Make sure Ollama is running and the model you want to test is pulled:
```bash
ollama pull qwen2.5-coder:3b
```
If your Ollama server runs on a custom host or port, pass `--api-base http://<host>:<port>` (or set `OLLAMA_API_BASE`).

---

## Command-Line Options

By default, `python -m Testing.newer_eval` runs the **full evaluation** (all 3 scenarios x all 22 prompts) using `ollama_chat/qwen2.5-coder:3b`.

| Flag | Alias | Default | Description |
|---|---|---|---|
| `--model` | — | `ollama_chat/qwen2.5-coder:3b` | Model ID with provider prefix (`ollama_chat/...` or `gemini/...`) |
| `--api-base` | — | `http://localhost:11434` | Local Ollama API URL (only used for Ollama models) |
| `--scenario` | `--scenarios` | All scenarios | One or more of: `normal`, `interfaces_down`, `different_subnets` |
| `--lines` | `--limit`, `-n` | All prompts (22) | Number of prompt lines to run per scenario |

---

## Usage Examples

**1. Full evaluation with default local Ollama model:**
```bash
python -m Testing.newer_eval
```

**2. Different local Ollama model and custom local API URL:**
```bash
python -m Testing.newer_eval --model ollama_chat/qwen2.5:7b --api-base http://localhost:11434
```

**3. Full evaluation with Google Gemini:**
```bash
python -m Testing.newer_eval --model gemini/gemini-2.5-flash
```

**4. Quick smoke test (single scenario, first 5 prompts):**
```bash
python -m Testing.newer_eval --model gemini/gemini-2.5-flash --scenario normal --lines 5
```

**5. Run specific scenarios with all prompts:**
```bash
python -m Testing.newer_eval --scenario normal different_subnets
```

---

## Evaluation Output

Results are saved per model under `evaluation_results/<model_name>/`:

- `normal.txt` — Both hosts are UP on the same subnet (`192.168.1.0/24`)
- `down.txt` — Interfaces on both hosts are `DOWN` (`interfaces_down`)
- `subnet_misconfiguration.txt` — Hosts are on different subnets (`192.168.1.0/24` vs. `192.168.2.0/24`)

Each prompt entry logs:
- Execution status and duration
- Question asked
- Exact tools and arguments called by the agent
- Agent's final response
- A `GRADE` / `NOTES` section for manual grading

---

## Troubleshooting

- **`ModuleNotFoundError` / missing package errors**: Make sure your virtual environment is activated, you ran `pip install -r requirements.txt`, and you are executing evaluation scripts from the project root using `python -m Testing.newer_eval`.
- **`GEMINI_API_KEY environment variable is not set`**: Set `$env:GEMINI_API_KEY` (PowerShell) or `export GEMINI_API_KEY` (bash/zsh) in the same terminal session before running.
- **`503 UNAVAILABLE` from Gemini**: Temporary high demand on Google's servers. Retry after a moment or use a stable model.
- **Ollama connection error**: Verify Ollama is running and reachable at `http://localhost:11434` (or pass `--api-base`).