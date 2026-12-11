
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
python chapter_02/01_first_agent.py
```

### 6. Install Dependency
```
pip install -r requirements.txt
```
## MCP Servers on the First Run

Many examples start MCP servers with `npx` (Node.js) or `uvx` (Python). The first time an example starts a server, `npx` or `uvx` downloads it, which can take from a few seconds to a minute or more; the examples wait long enough for that. To download every server ahead of time, run:

```bash
python tools/check_repo.py --servers
```
