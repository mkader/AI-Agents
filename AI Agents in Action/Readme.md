
* Code - https://github.com/cxbxmxcx/AI-Agent-Workflows

### 2. Install the Prerequisites

- **Python 3.11 or later.**,  **Node.js 20 or later.**
- **Graphviz.** Chapter 4 draws agent graphs with `draw_graph(...).view()`, which needs the Graphviz programs on your `PATH`, not only the Python package. Install them from [graphviz.org](https://graphviz.org/download/).
- **Docker, or the Phoenix server (chapter 7).** The tracing examples send their traces to Phoenix. Either start the container named at the top of each chapter 7 tracing file, or skip Docker and start the same server with `phoenix serve`. On Python 3.12 and later, `requirements.txt` installs the `phoenix` command; on Python 3.11, use Docker.

### 3. Create Your Environment
#### On Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

### 6. Run the Code
```bash
python 02_code/01_agent.py
```

#### Output 
* contains last line "OPENAI_API_KEY is not set, skipping trace export"

  <img width="572" height="157" alt="image" src="https://github.com/user-attachments/assets/dce8ed9d-8cb1-4266-9728-64453004899b" />

* Why it appears:
  * The OpenAI Agents SDK has tracing turned on by default.
  * After each run it tries to send a trace (a record of the steps the agent took) to OpenAI's platform at platform.openai.com.
  * That upload needs an OPENAI_API_KEY. Your Azure OpenAI key doesn't work there, so the SDK skips the upload and prints the warning.
* Fix:
  * I turned tracing off in 01_agent.py with set_tracing_disabled(True), so the message should no longer appear.
    <img width="927" height="582" alt="image" src="https://github.com/user-attachments/assets/ed4366b9-1e0a-4ad5-8164-194ed58a089e" />

  * No code change, add this line to your .env file instead: ``` OPENAI_AGENTS_DISABLE_TRACING=1 ```
  
### 6. Install Dependency
```
pip install -r requirements.txt
```
## MCP Servers on the First Run

Many examples start MCP servers with `npx` (Node.js) or `uvx` (Python). The first time an example starts a server, `npx` or `uvx` downloads it, which can take from a few seconds to a minute or more; the examples wait long enough for that. To download every server ahead of time, run:

```bash
python tools/check_repo.py --servers
```
