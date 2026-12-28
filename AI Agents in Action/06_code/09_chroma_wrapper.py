
import sys, os, json, shutil, subprocess, threading

stdout_lock = threading.Lock()

def send_stdout(message):
    """Write one JSON-RPC message to the MCP client."""
    data = json.dumps(message).encode("utf-8") + b"\n"

    with stdout_lock:
        sys.stdout.buffer.write(data)
        sys.stdout.buffer.flush()

def main():
    uvx_path = shutil.which("uvx")

    if not uvx_path:
        raise RuntimeError("uvx.exe not found")

    command = [
        uvx_path,
        "--quiet",
        "--python", "3.12",
        "--with", "chromadb==1.5.9",
        "--with", "pydantic<2.14",
        "chroma-mcp@0.2.6",
        "--client-type", "persistent",
        "--data-dir", "chroma_script_store",
    ]

    process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=0,
    )

    def forward_input():
        try:
            while True:
                line = sys.stdin.buffer.readline()

                if not line:
                    break

                try:
                    request = json.loads(line)
                except json.JSONDecodeError:
                    process.stdin.write(line)
                    process.stdin.flush()
                    continue

                # Handle the newer discovery probe ourselves.
                if request.get("method") == "server/discover":
                    response = {
                        "jsonrpc": "2.0",
                        "id": request.get("id"),
                        "error": {
                            "code": -32601,
                            "message": "Method 'server/discover' is not available."
                        }
                    }

                    send_stdout(response)
                    continue

                # Forward normal MCP requests to Chroma.
                process.stdin.write(line)
                process.stdin.flush()

        except (BrokenPipeError, OSError):
            pass
        finally:
            try:
                process.stdin.close()
            except OSError:
                pass

    def forward_stderr():
        for line in process.stderr:
            sys.stderr.buffer.write(line)
            sys.stderr.buffer.flush()

    threading.Thread(
        target=forward_input,
        daemon=True
    ).start()

    threading.Thread(
        target=forward_stderr,
        daemon=True
    ).start()

    # Forward Chroma's JSON-RPC responses.
    for line in process.stdout:
        try:
            message = json.loads(line)

            if (
                isinstance(message, dict)
                and message.get("jsonrpc") == "2.0"
            ):
                with stdout_lock:
                    sys.stdout.buffer.write(line)
                    sys.stdout.buffer.flush()
            else:
                sys.stderr.buffer.write(line)
                sys.stderr.buffer.flush()

        except (json.JSONDecodeError, UnicodeDecodeError):
            # Chroma startup messages must not enter the MCP channel.
            sys.stderr.buffer.write(line)
            sys.stderr.buffer.flush()

    return process.wait()


if __name__ == "__main__":
    sys.exit(main())
