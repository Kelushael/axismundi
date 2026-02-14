import dearpygui.dearpygui as dpg
import threading
import queue
import sys
import os

# Colorama is for CLI, but we can reuse its Fore/Style constants for logging visual consistency.
from colorama import Fore, Style, init
init() # Initialize colorama for standard terminal output (even if we're not using it directly for DPG)

# Assuming accessmundi.core and config are accessible via import path manipulation
# For a proper package, this might be handled differently, but for -e . install, it should work.
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(script_dir, '..')))

from accessmundi import config
from accessmundi.core import execute_tool_command, tool_registry, API_BASE # Import necessary core components
import requests
import json

# --- GUI Global State ---
log_queue = queue.Queue() # Queue for messages to be displayed in the log window
input_queue = queue.Queue() # Queue for user input from the chat box
ui_command_queue = queue.Queue() # Queue for UI commands to be displayed in the UI projection window

# --- DPG Callbacks ---
def _log_message(sender, app_data, user_data):
    # user_data is expected to be a string, potentially with ANSI codes
    # DPG doesn't interpret ANSI, so we strip them for display but keep for raw logging potential
    clean_message = "".join(char for char in user_data if ord(char) > 31 or char == '\n' or char == '\t') # Simple ANSI strip
    dpg.add_text(clean_message, parent="log_window", wrap=0)
    # Autoscroll to bottom
    dpg.set_y_scroll("log_window", dpg.get_y_scroll_max("log_window"))

def _send_chat_input(sender, app_data, user_data):
    text = dpg.get_value("chat_input")
    if text.strip():
        input_queue.put(text)
        dpg.set_value("chat_input", "") # Clear input after sending

def _update_log_window():
    while not log_queue.empty():
        message = log_queue.get()
        if isinstance(message, tuple) and message[0] == "clear_log":
            dpg.delete_item("log_window", children_only=True)
        else:
            _log_message(None, None, message) # Process and add to DPG window

def _update_ui_projection_window():
    while not ui_command_queue.empty():
        ui_commands = ui_command_queue.get()
        _render_ui_projection(ui_commands)

def _render_ui_projection(ui_commands):
    # Clear previous UI
    for item in dpg.get_item_children("ui_projection_panel", 1):
        dpg.delete_item(item)

    # Render new UI based on commands
    if ui_commands:
        for cmd in ui_commands:
            widget_type = cmd.get("widget")
            widget_props = cmd.get("props", {})
            
            if widget_type == "button":
                # DPG callbacks need to be defined *before* usage or use a lambda/partial
                # For simplicity, we'll just add a button without a dynamic callback for now
                dpg.add_button(label=widget_props.get("label", "Button"), parent="ui_projection_panel")
            elif widget_type == "text":
                dpg.add_text(widget_props.get("content", ""), parent="ui_projection_panel")
            elif widget_type == "input_text":
                dpg.add_input_text(label=widget_props.get("label", "Input"), hint=widget_props.get("hint", ""), parent="ui_projection_panel")
            # Add more widget types as needed

# --- Core Integration Thread ---
def _core_loop_thread(token):
    # This mimics the start_repl loop, but adapted for GUI interaction
    global API_BASE # Ensure API_BASE can be updated dynamically

    headers = {"Authorization": f"Bearer {token}"}
    thread_id = config.load()["thread_id"]

    GUI_BANNER = r"""
 █████╗ ██╗  ██╗██╗███████╗    
██╔══██╗╚██╗██╔╝██║██╔════╝    
███████║ ╚███╔╝ ██║███████╗    
██╔══██║ ██╔██╗ ██║╚════██║    
██║  ██║██╔╝ ██╗██║███████║    
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚══════╝    
    """
    
    # Display initial banner upon thread start
    # Note: dpg.delete_item must be called on the main thread, will be handled by main_gui loop
    log_queue.put(("clear_log")) # Signal main thread to clear log
    for line in GUI_BANNER.strip().split('\n'):
        log_queue.put(f"{Fore.CYAN}{Style.BRIGHT}{line}{Style.RESET_ALL}")
    log_queue.put(f"{Fore.GREEN}>> SYSTEM: ONLINE | {API_BASE}{Style.RESET_ALL}")
    log_queue.put(f"{Fore.GREEN}>> SOUL: CONNECTED{Style.RESET_ALL}")
    log_queue.put(f"{Fore.GREEN}>> ARCHITECT: MARCUS{Style.RESET_ALL}\n")

    while True:
        user_input = input_queue.get() # Blocks until user inputs something
        if user_input is None: # Poison pill to stop thread
            break

        log_queue.put(f"{Fore.BLUE}Sovereign> {user_input}{Style.RESET_ALL}")

        if not user_input.strip(): continue
        if user_input.lower() in ["exit", "quit"]:
            log_queue.put(f"{Fore.YELLOW}>> Severing Connection...{Style.RESET_ALL}")
            break
        
        # --- SLASH COMMANDS (Local Control) ---
        if user_input.startswith("/"):
            cmd_parts = user_input.split(maxsplit=1)
            cmd = cmd_parts[0].lower()
            args = cmd_parts[1] if len(cmd_parts) > 1 else ""

            if cmd == "/clear":
                log_queue.put(("clear_log")) # Signal main thread to clear log
                for line in GUI_BANNER.strip().split('\n'):
                    log_queue.put(f"{Fore.CYAN}{Style.BRIGHT}{line}{Style.RESET_ALL}")
                log_queue.put(f"{Fore.GREEN}>> SYSTEM: ONLINE | {API_BASE}{Style.RESET_ALL}")
                log_queue.put(f"{Fore.GREEN}>> SOUL: CONNECTED{Style.RESET_ALL}")
                log_queue.put(f"{Fore.GREEN}>> ARCHITECT: MARCUS{Style.RESET_ALL}\n")
                continue
            elif cmd == "/status":
                log_queue.put(f"{Fore.CYAN}>> Server: {API_BASE}{Style.RESET_ALL}")
                log_queue.put(f"{Fore.CYAN}>> Thread: {thread_id}{Style.RESET_ALL}")
                continue
            elif cmd == "/set_server":
                if args:
                    try:
                        config_cfg = config.load()
                        config_cfg["server_url"] = args
                        config.save(config_cfg)
                        API_BASE = args # Update local API_BASE for core thread
                        log_queue.put(f"{Fore.GREEN}>> Server URL updated to: {API_BASE}{Style.RESET_ALL}")
                    except Exception as e:
                        log_queue.put(f"{Fore.RED}>> Error setting server URL: {e}{Style.RESET_ALL}")
                else:
                    log_queue.put(f"{Fore.YELLOW}>> Usage: /set_server <new_url>{{Style.RESET_ALL}}")
                continue
        
        # --- THE TRANSMISSION ---
        log_queue.put(f"{Fore.BLACK}{Style.BRIGHT}...transmitting...{Style.RESET_ALL}")
        
        payload = {
            "message": user_input,
            "thread_id": thread_id,
            "max_tokens": 2000
        }
        
        try:
            res = requests.post(f"{API_BASE}/api/chat", json=payload, headers=headers)
            
            if res.status_code == 200:
                response_data = res.json()
                
                if "tool_code" in response_data:
                    tool_command = response_data["tool_code"]
                    tool_name = tool_command.get("name")
                    tool_args = tool_command.get("parameters", {})
                    
                    tool_output = execute_tool_command(tool_name, **tool_args)
                    log_queue.put(f"{Fore.YELLOW}[MCP] Tool Output: {tool_output}{{Style.RESET_ALL}}")
                elif "ui_command" in response_data: # New: UI Commands
                    ui_commands = response_data["ui_command"]
                    ui_command_queue.put(ui_commands) # Queue UI commands
                else:
                    ai_text = response_data.get("response", "")
                    log_queue.put(f"{Fore.WHITE}{ai_text}{{Style.RESET_ALL}}")

            else:
                log_queue.put(f"{Fore.RED}>> ERROR {res.status_code}: {res.text}{{Style.RESET_ALL}}")

        except requests.exceptions.ConnectionError as e:
            log_queue.put(f"{Fore.RED}>> NETWORK ERROR: Could not connect to {API_BASE}. Ensure the server is running and the URL is correct. ({e}){{Style.RESET_ALL}}")
        except json.JSONDecodeError:
            log_queue.put(f"{Fore.RED}>> SERVER ERROR: Received non-JSON response from server. Raw response: {res.text}{{Style.RESET_ALL}}")
        except Exception as e:
            log_queue.put(f"{Fore.RED}>> AN UNEXPECTED ERROR OCCURRED: {e}{{Style.RESET_ALL}}")

def main_gui():
    dpg.create_context()

    # --- Main Window --- 
    with dpg.window(label="Axis Mundi Sovereign GUI", tag="main_window", width=1200, height=800):
        with dpg.group(horizontal=True):
            # Left Panel: Log and Chat Input
            with dpg.child_window(width=-200, height=-1):
                dpg.add_text("Sovereign Log", color=[255, 255, 0])
                dpg.add_child_window(tag="log_window", width=-1, height=-50, border=True)
                dpg.add_input_text(hint="Type your command...", on_enter=True, callback=_send_chat_input, tag="chat_input", width=-1)
            
            # Right Panel: UI Projection
            with dpg.child_window(width=-1, height=-1, border=True):
                dpg.add_text("UI Projection", color=[0, 255, 255])
                dpg.add_spacer(height=5)
                dpg.add_group(tag="ui_projection_panel", width=-1, height=-1)

    # --- Authentication (Blocking) ---
    # This needs to be done on the main thread or handled carefully
    # For simplicity here, we'll assume authentication happens before GUI is fully interactive
    # In a real app, a login DPG window would pop up.
    # For now, let's mock the token for initial testing.
    # token = config.get_token()
    # if not token: 
    #     print("Please authenticate via the CLI first (run 'accessmundi').")
    #     return
    # We need to adapt the core authenticate function to DPG or handle token beforehand
    
    # For now, get token from config (assuming it's set via CLI or previous run)
    token = config.get_token()
    if not token:
        print("No token found. Please run 'accessmundi' in the terminal to authenticate first.")
        dpg.destroy_context()
        sys.exit(1)
    
    # Start the core logic in a separate thread
    core_thread = threading.Thread(target=_core_loop_thread, args=(token,), daemon=True)
    core_thread.start()

    dpg.create_viewport(title='Axis Mundi Sovereign GUI', width=1200, height=800)
    dpg.setup_dearpygui()
    dpg.show_viewport()
    # dpg.set_primary_window("main_window", True) # Set primary window if needed

    while dpg.is_dearpygui_running():
        _update_log_window() # Process log messages in the main DPG thread
        _update_ui_projection_window() # Process UI commands in the main DPG thread
        dpg.render_dearpygui_frame()

    # Clean up
    input_queue.put(None) # Signal core thread to stop
    core_thread.join()
    dpg.destroy_context()

if __name__ == "__main__":
    main_gui()
