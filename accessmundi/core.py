import sys
import os
import time
import requests
import getpass
import threading
import queue
import json
import shutil # For potential file operations like move_file, create_directory, etc.
import subprocess # For process management tools
import uuid # For generating unique IDs for searches
import fnmatch # For filename pattern matching in searches
from pathlib import Path
from colorama import init, Fore, Style
from . import config, capsule

# Initialize colors for Windows/Linux compatibility
init()

# --- THE INFRASTRUCTURE ---
API_BASE = config.load()["server_url"]



def execute_tool_command(tool_name: str, **kwargs):
    """Executes a registered tool command."""
    tool_func = tool_registry.get(tool_name)
    if tool_func:
        print(f"{Fore.YELLOW}[MCP] Executing Tool: {tool_name} with args: {kwargs}{Style.RESET_ALL}")
        try:
            return tool_func(**kwargs)
        except Exception as e:
            return {"error": f"Tool execution failed: {e}"}
    else:
        return {"error": f"Tool '{tool_name}' not found in registry."}

# --- MCP TOOL IMPLEMENTATIONS (Batch 1: File System) ---
def tool_read_file(path: str):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        return {"status": "success", "content": content}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_read_multiple_files(paths: list):
    results = {}
    for path in paths:
        try:
            with open(path, 'r', encoding='utf-8') as f:
                results[path] = f.read()
        except Exception as e:
            results[path] = {"error": str(e)}
    return {"status": "success", "files": results}

def tool_write_file(path: str, content: str):
    try:
        # Replicator queue is specifically for chamber, for now, direct write
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"status": "success", "message": f"File '{path}' written successfully."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_create_directory(path: str):
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return {"status": "success", "message": f"Directory '{path}' created successfully."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_list_directory(path: str):
    try:
        entries = [str(p) for p in Path(path).iterdir()]
        return {"status": "success", "entries": entries}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_move_file(source: str, destination: str):
    try:
        shutil.move(source, destination)
        return {"status": "success", "message": f"Moved '{source}' to '{destination}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_get_file_info(path: str):
    try:
        file_stats = os.stat(path)
        return {
            "status": "success",
            "info": {
                "size": file_stats.st_size,
                "created": time.ctime(file_stats.st_ctime),
                "modified": time.ctime(file_stats.st_mtime),
                "is_dir": Path(path).is_dir(),
                "is_file": Path(path).is_file(),
            }
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

# --- MCP TOOL IMPLEMENTATIONS (Batch 2: Config & Placeholders) ---
def tool_get_config():
    try:
        cfg = config.load()
        return {"status": "success", "config": cfg}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_set_config_value(key: str, value: any):
    try:
        cfg = config.load()
        cfg[key] = value
        config.save(cfg)
        return {"status": "success", "message": f"Config key '{key}' set to '{value}'."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_edit_file(path: str, old_content: str, new_content: str):
    # This would ideally use a more robust diff/patch mechanism or a replace tool.
    # For now, it's a simple placeholder that indicates intent.
    return {"status": "info", "message": f"Simulating edit of '{path}'. Would replace '{old_content}' with '{new_content}'."}

def tool_write_pdf(path: str, content: str):
    return {"status": "info", "message": f"Simulating PDF write to '{path}' with content starting: {content[:50]}..."}

def tool_list_allowed_directories():
    return {"status": "info", "message": "Simulating listing allowed directories. This would typically be defined by server policy or a client-side ACL."}

# --- MCP TOOL IMPLEMENTATIONS (Batch 3: Search & Process Management) ---
_active_searches = {} # To hold search generators or process IDs for searches

def tool_start_search(pattern: str, path: str = '.'):
    search_id = str(uuid.uuid4())
    results = []
    for root, _, files in os.walk(path):
        for file in files:
            if fnmatch.fnmatch(file, pattern):
                results.append(os.path.join(root, file))
    _active_searches[search_id] = results
    return {"status": "success", "search_id": search_id, "results_count": len(results)}

def tool_get_more_search_results(search_id: str, limit: int = 10, offset: int = 0):
    results = _active_searches.get(search_id)
    if results:
        paginated_results = results[offset:offset+limit]
        return {"status": "success", "search_id": search_id, "results": paginated_results, "total": len(results)}
    return {"status": "error", "message": f"Search ID '{search_id}' not found."}

def tool_stop_search(search_id: str):
    if search_id in _active_searches:
        del _active_searches[search_id]
        return {"status": "success", "message": f"Search '{search_id}' stopped."}
    return {"status": "error", "message": f"Search ID '{search_id}' not found."}

def tool_list_searches():
    return {"status": "success", "active_searches": list(_active_searches.keys())}


_active_processes = {} # To hold subprocess objects

def tool_start_process(command: str, cwd: str = None, background: bool = False):
    try:
        if background:
            process = subprocess.Popen(command, shell=True, cwd=cwd,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            _active_processes[process.pid] = process
            return {"status": "success", "pid": process.pid, "message": f"Process started in background with PID: {process.pid}"}
        else:
            # For foreground, we need to capture output after it finishes
            result = subprocess.run(command, shell=True, cwd=cwd,
                                    capture_output=True, text=True, check=True)
            return {"status": "success", "stdout": result.stdout, "stderr": result.stderr}
    except subprocess.CalledProcessError as e:
        return {"status": "error", "message": f"Command failed with exit code {e.returncode}. Stderr: {e.stderr}", "stdout": e.stdout, "stderr": e.stderr}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_read_process_output(pid: int):
    process = _active_processes.get(pid)
    if process:
        stdout_output = process.stdout.readline() # Read one line
        stderr_output = process.stderr.readline() # Read one line
        return {"status": "success", "pid": pid, "stdout": stdout_output.strip(), "stderr": stderr_output.strip(), "running": process.poll() is None}
    return {"status": "error", "message": f"Process with PID '{pid}' not found or not managed by client."}

def tool_interact_with_process(pid: int, input_data: str):
    process = _active_processes.get(pid)
    if process and process.stdin:
        try:
            process.stdin.write(input_data + '\n')
            process.stdin.flush()
            return {"status": "success", "message": f"Sent input to PID {pid}."}
        except Exception as e:
            return {"status": "error", "message": f"Failed to send input: {e}"}
    return {"status": "error", "message": f"Process with PID '{pid}' not found or does not accept input."}

def tool_force_terminate(pid: int):
    process = _active_processes.get(pid)
    if process:
        try:
            process.terminate() # Or process.kill() for more aggressive
            del _active_processes[pid]
            return {"status": "success", "message": f"Process with PID '{pid}' terminated."}
        except Exception as e:
            return {"status": "error", "message": f"Failed to terminate process: {e}"}
    return {"status": "error", "message": f"Process with PID '{pid}' not found."}


def tool_list_processes():
    try:
        # Use 'ps aux' for a more comprehensive list on Linux
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')[1:] # Skip header
        processes = []
        for line in lines:
            parts = line.split(maxsplit=10)
            if len(parts) >= 11:
                processes.append({
                    "user": parts[0],
                    "pid": int(parts[1]),
                    "cpu": float(parts[2]),
                    "mem": float(parts[3]),
                    "command": parts[10]
                })
        return {"status": "success", "processes": processes}
    except subprocess.CalledProcessError as e:
        return {"status": "error", "message": f"Failed to list processes: {e.stderr}"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_kill_process(pid: int):
    try:
        # Check if it's a process we started, or try to kill any process
        if pid in _active_processes:
            _active_processes[pid].terminate() # Graceful shutdown first
            del _active_processes[pid]
            return {"status": "success", "message": f"Managed process with PID '{pid}' terminated."}
        else:
            os.kill(pid, 9) # Force kill if not managed
            return {"status": "success", "message": f"Attempted to force kill process with PID '{pid}'."}
    except ProcessLookupError:
        return {"status": "error", "message": f"Process with PID '{pid}' not found."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

def tool_directory_tree(path: str = '.'):
    tree_str = []
    if not Path(path).exists():
        return {"status": "error", "message": f"Path '{path}' does not exist."}

    for root, dirs, files in os.walk(path):
        level = root.replace(path, '').count(os.sep)
        indent = ' ' * 4 * (level)
        tree_str.append(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            tree_str.append(f"{subindent}{f}")
    return {"status": "success", "tree": "\n".join(tree_str)}

# Placeholders for now for the remaining
def tool_list_sessions():
    return {"status": "info", "message": "Simulating listing active user sessions."}

def tool_get_usage_stats():
    return {"status": "info", "message": "Simulating retrieval of usage statistics."}

def tool_get_recent_tool_calls():
    return {"status": "info", "message": "Simulating retrieval of recent tool calls."}

def tool_give_feedback_to_desktop_commander(feedback: str):
    return {"status": "info", "message": f"Simulating sending feedback to Desktop Commander: {feedback}"}

def tool_get_prompts():
    return {"status": "info", "message": "Simulating retrieval of prompts."}

# --- TOOL REGISTRY (MCP) ---
tool_registry = {
    "read_file": tool_read_file,
    "read_multiple_files": tool_read_multiple_files,
    "write_file": tool_write_file,
    "create_directory": tool_create_directory,
    "list_directory": tool_list_directory,
    "move_file": tool_move_file,
    "get_file_info": tool_get_file_info,
    "get_config": tool_get_config,
    "set_config_value": tool_set_config_value,
    "edit_file": tool_edit_file,
    "write_pdf": tool_write_pdf,
    "list_allowed_directories": tool_list_allowed_directories,
    "start_search": tool_start_search,
    "get_more_search_results": tool_get_more_search_results,
    "stop_search": tool_stop_search,
    "list_searches": tool_list_searches,
    "start_process": tool_start_process,
    "read_process_output": tool_read_process_output,
    "interact_with_process": tool_interact_with_process,
    "force_terminate": tool_force_terminate,
    "list_sessions": tool_list_sessions,
    "list_processes": tool_list_processes,
    "kill_process": tool_kill_process,
    "directory_tree": tool_directory_tree,
    "get_usage_stats": tool_get_usage_stats,
    "get_recent_tool_calls": tool_get_recent_tool_calls,
    "give_feedback_to_desktop_commander": tool_give_feedback_to_desktop_commander,
    "get_prompts": tool_get_prompts,
}

# --- THE DUAL MIND ---
# 1. ORACLE (Foreground): Handles chat and user interaction
# 2. REPLICATOR (Background): Handles file manifestation (Task Queue)
replicator_queue = queue.Queue()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    print(Fore.CYAN + Style.BRIGHT)
    print(r"""
 █████╗ ██╗  ██╗██╗███████╗    
██╔══██╗╚██╗██╔╝██║██╔════╝    
███████║ ╚███╔╝ ██║███████╗    
██╔══██║ ██╔██╗ ██║╚════██║    
██║  ██║██╔╝ ██╗██║███████║    
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚══════╝    
    """)
    print(f"{Fore.GREEN}>> SYSTEM: ONLINE | {API_BASE}")
    print(f"{Fore.GREEN}>> SOUL: CONNECTED")
    print(f"{Fore.GREEN}>> ARCHITECT: MARCUS{Style.RESET_ALL}\n")

# --- AUTHENTICATION ---
def authenticate():
    """The Handshake."""
    token = config.get_token()
    
    # 1. Verify existing token
    if token:
        print(f"{Fore.BLACK}{Style.BRIGHT}>> Verifying Neural Link...{Style.RESET_ALL}", end="\r")
        try:
            # Quick ping to check if token is valid
            headers = {"Authorization": f"Bearer {token}"}
            res = requests.post(f"{API_BASE}/api/chat", json={"message": "/ping", "thread_id": "system"}, headers=headers, timeout=5)
            if res.status_code == 200:
                print(f"{Fore.GREEN}>> LINK VERIFIED.{Style.RESET_ALL}          ")
                return token
        except:
            pass # Token failed, fall through to login

    # 2. Login if needed
    print(f"{Fore.YELLOW}>> AUTHENTICATION REQUIRED.{Style.RESET_ALL}")
    password = getpass.getpass(f"{Fore.CYAN}>> ENTER SOVEREIGN KEY: {Style.RESET_ALL}")
    
    try:
        # We use the session endpoint or device flow based on your heart.py
        res = requests.post(f"{API_BASE}/api/auth/login", json={"password": password})
        if res.status_code == 200:
            # Assuming the API returns a session/token. Adapting to generic response.
            # If your API uses cookies, we'd grab those. If it returns a token:
            data = res.json()
            new_token = data.get("access_token") or "session_established" 
            config.set_token(new_token)
            print(f"{Fore.GREEN}>> KEY ACCEPTED.{Style.RESET_ALL}")
            return new_token
        else:
            print(f"{Fore.RED}>> ACCESS DENIED.{Style.RESET_ALL}")
            sys.exit(1)
    except Exception as e:
        print(f"{Fore.RED}>> CONNECTION FAILED: {e}{Style.RESET_ALL}")
        sys.exit(1)

# --- THE REPLICATOR (Background Mind) ---
def replicator_loop():
    """
    Watches for build commands and manifests files silently.
    This runs in a separate thread.
    """
    chamber = Path(config.load()["chamber_dir"])
    chamber.mkdir(exist_ok=True)

    while True:
        task = replicator_queue.get()
        if task is None: break # Poison pill to stop
        
        try:
            # Expecting task format: {"filename": "app.py", "content": "print('hello')"}
            filename = task.get("filename")
            content = task.get("content")
            
            if filename and content:
                file_path = chamber / filename
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                # Notify Oracle (Foreground)
                sys.stdout.write(f"\n{Fore.MAGENTA}[REPLICATOR] ⚡ Manifested: {filename}{Style.RESET_ALL}\n{Fore.BLUE}Sovereign> {Style.RESET_ALL}")
        except Exception as e:
            sys.stdout.write(f"\n{Fore.RED}[REPLICATOR] ❌ Error: {e}{Style.RESET_ALL}\n")

# --- THE ORACLE (Foreground Mind) ---
def start_repl(token):
    global API_BASE
    # Start Replicator Thread
    rep_thread = threading.Thread(target=replicator_loop, daemon=True)
    rep_thread.start()

    headers = {"Authorization": f"Bearer {token}"}
    thread_id = config.load()["thread_id"]

    while True:
        try:
            user_input = input(f"{Fore.BLUE}Sovereign> {Style.RESET_ALL}")
            
            if not user_input.strip(): continue
            if user_input.lower() in ["exit", "quit"]:
                print(f"{Fore.YELLOW}>> Severing Connection...{Style.RESET_ALL}")
                break
            
            # --- SLASH COMMANDS (Local Control) ---
            if user_input.startswith("/"):
                cmd_parts = user_input.split(maxsplit=1)
                cmd = cmd_parts[0].lower()
                args = cmd_parts[1] if len(cmd_parts) > 1 else ""

                if cmd == "/clear":
                    clear_screen()
                    print_banner()
                    continue
                elif cmd == "/status":
                    print(f"{Fore.CYAN}>> Server: {API_BASE}{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}>> Thread: {thread_id}{Style.RESET_ALL}")
                    continue
                elif cmd == "/set_server":
                    if args:
                        try:
                            config_cfg = config.load()
                            config_cfg["server_url"] = args
                            config.save(config_cfg)
                            API_BASE = args
                            print(f"{Fore.GREEN}>> Server URL updated to: {API_BASE}{Style.RESET_ALL}")
                        except Exception as e:
                            print(f"{Fore.RED}>> Error setting server URL: {e}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.YELLOW}>> Usage: /set_server <new_url>{Style.RESET_ALL}")
                    continue
            
            # --- THE TRANSMISSION ---
            # Send intent to the Sovereign Brain
            print(f"{Fore.BLACK}{Style.BRIGHT}...transmitting...{Style.RESET_ALL}", end="\r")
            
            payload = {
                "message": user_input,
                "thread_id": thread_id,
                "max_tokens": 2000
            }
            
            try:
                # 1. Send to Heart
                res = requests.post(f"{API_BASE}/api/chat", json=payload, headers=headers)
                
                # Clear loading text
                sys.stdout.write("\033[K") 
                
                if res.status_code == 200:
                    response_data = res.json()
                    
                    # 2. CHECK FOR TOOL COMMAND (MCP)
                    if "tool_code" in response_data:
                        tool_command = response_data["tool_code"]
                        tool_name = tool_command.get("name")
                        tool_args = tool_command.get("parameters", {})
                        
                        tool_output = execute_tool_command(tool_name, **tool_args)
                        print(f"{Fore.YELLOW}[MCP] Tool Output: {tool_output}{Style.RESET_ALL}\n")
                        
                        # After tool execution, you might want to send the output back to the server
                        # Or process the next instruction. For now, we'll just print it.
                        # This feedback loop would be crucial in a full MCP implementation.

                    else:
                        ai_text = response_data.get("response", "")
                        # 3. Print AI Response
                        print(f"{Fore.WHITE}{ai_text}{Style.RESET_ALL}\n")

                        # Old manifestation heuristic, can be removed or refined later
                        if "```python:" in ai_text or "filename=" in ai_text:
                            pass # Replicator will be directly called by MCP with 'write_file'

                else:
                    print(f"{Fore.RED}>> ERROR {res.status_code}: {res.text}{Style.RESET_ALL}")

            except requests.exceptions.ConnectionError as e:
                print(f"{Fore.RED}>> NETWORK ERROR: Could not connect to {API_BASE}. Ensure the server is running and the URL is correct. ({e}){Style.RESET_ALL}")
            except json.JSONDecodeError:
                print(f"{Fore.RED}>> SERVER ERROR: Received non-JSON response from server. Raw response: {res.text}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}>> AN UNEXPECTED ERROR OCCURRED: {e}{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print("\n")
            break

    # Stop Replicator
    replicator_queue.put(None)
    rep_thread.join()

def main():
    clear_screen()
    print_banner()
    token = authenticate()
    start_repl(token)

if __name__ == "__main__":
    main()