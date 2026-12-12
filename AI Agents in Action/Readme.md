
* Code - https://github.com/cxbxmxcx/AI-Agent-Workflows

* Install the Prerequisites
  * &gt;= Python 3.11 , Node.js 20
  * Graphviz - draws agent graphs with `draw_graph(...).view()`, which needs the Graphviz programs on your `PATH`, not only the Python package. Install them from [graphviz.org](https://graphviz.org/download/).
  * Docker or the Phoenix server - The tracing examples send their traces to Phoenix.
 
* Create Your Environment - On Windows:
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```
* Install Dependency ``` pip install -r requirements.txt ```

* Run the Code ``` python 02_code/01_agent.py ```

* Output 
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
  
* MCP 
  * Claude Desktop on Windows - [Download and install](https://claude.ai/claude-code/desktop-download)
    * ISSUE 1 : When i run ```mcp install server.py``` on VSC, throws ```"Claude app not found"```.
      * Quick Fixes
        * Open the app and let it initialize so it creates its configuration folder.
        * %APPDATA%\Claude is missing, look under %LocalAppData%\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Roaming\Claude (or copy that Claude folder into %APPDATA%).
      * Try Again ```mcp install server.py``` on VSC, you see added server message
  
       <img width="767" height="137" alt="image" src="https://github.com/user-attachments/assets/ec545fe1-3b5f-4dc8-9d69-8f0019891147" />
    * ISSUE 2: After restart not seeing "Developer" Menu from  File > Settings > Developer.
      * Help > Troubleshooting > Enable Developer Mode. Claude will restart and add a Developer menu where you can click Reload MCP Configuration or Open Developer Config File
      * Settings > Desktop app > Manage > Extensions to see your configured local MCP servers.
      * File > Developer
        * open mcp log menu -> %AppData%\Local\Claude\logs\mcp.log
        * open app config file menu -> %AppData%\Local\Claude-Data\claude_\claude_desktop_config.json
        * open developer config file menu -> %AppData%\Local\Claude-Data\claude_\developer_settings.json
      * But %AppData%\Roaming\Claude\claude_desktop_config.json contains { "mcpServers": {...} }
      * FIX
        * Copy mcpServers from %AppData%\Roaming\Claude\claude_desktop_config.json to %AppData%\Local\Claude-Data\claude_\claude_desktop_config.json (via File > Developer > Open App Config File). Restart
      * you can see research tools
  
       <img width="1391" height="772" alt="image" src="https://github.com/user-attachments/assets/0fc77c75-e3a6-43dd-be7c-1ca9acbfceda" />
          
  * MCP Servers on the First Run
    * Many examples start MCP servers with `npx` (Node.js) or `uvx` (Python).
    * The first time an example starts a server, `npx` or `uvx` downloads it, which can take from a few seconds to a minute or more; the examples wait long enough for that.
    * To download every server ahead of time, run: ``` python tools/check_repo.py --servers ```
