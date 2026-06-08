import html
import os
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .larkcli import (
    CONFIG_FILE,
    ENV_KEY_MAP,
    clear_config,
    delete_config_value,
    export_config,
    get_config_value,
    list_config_values,
    import_config,
    set_config_value,
    validate_config,
)
from .api import APIHandler, parse_json_body

HOST = "127.0.0.1"
PORT = 8000


class LarkCliWebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        route = parsed.path
        query = parse_qs(parsed.query)

        # API routes
        if route.startswith("/api/"):
            return self.handle_api_get(route, query)

        # UI routes
        if route == "/":
            self.respond(self.render_home())
        elif route == "/messenger":
            self.respond(self.render_messenger())
        elif route == "/docs":
            self.respond(self.render_docs())
        elif route == "/tasks":
            self.respond(self.render_tasks())
        elif route == "/calendar":
            self.respond(self.render_calendar())
        elif route == "/sheets":
            self.respond(self.render_sheets())
        elif route == "/slides":
            self.respond(self.render_slides())
        elif route == "/config":
            self.respond(self.render_config_home())
        elif route == "/set":
            self.respond(self.render_set_form())
        elif route == "/get":
            self.respond(self.render_get_form())
        elif route == "/delete":
            self.respond(self.render_delete_form())
        elif route == "/list":
            self.respond(self.render_list())
        elif route == "/validate":
            self.respond(self.render_validate())
        elif route == "/show":
            self.respond(self.render_show())
        elif route == "/export":
            self.respond(self.render_export_form())
        elif route == "/import":
            self.respond(self.render_import_form())
        elif route == "/clear":
            self.respond(self.render_clear_form())
        else:
            self.respond(self.render_not_found(), status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        route = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        data = self.rfile.read(length).decode("utf-8")

        # API routes
        if route.startswith("/api/"):
            return self.handle_api_post(route, data)

        # Form-based routes
        form = parse_qs(data)

        if route == "/set":
            key = form.get("key", [""])[0].strip()
            value = form.get("value", [""])[0].strip()
            if key and value:
                set_config_value(key, value)
                message = f"Saved config '{html.escape(key)}'."
            else:
                message = "Key and value are required."
            self.respond(self.render_config_home(message))
        elif route == "/get":
            key = form.get("key", [""])[0].strip()
            if not key:
                message = "Key is required."
            else:
                value = get_config_value(key)
                if value is None:
                    message = f"Config key '{html.escape(key)}' not found."
                else:
                    message = f"Value for '{html.escape(key)}': {html.escape(str(value))}."
            self.respond(self.render_config_home(message))
        elif route == "/delete":
            key = form.get("key", [""])[0].strip()
            if not key:
                message = "Key is required."
            elif delete_config_value(key):
                message = f"Deleted config '{html.escape(key)}'."
            else:
                message = f"Config key '{html.escape(key)}' not found."
            self.respond(self.render_config_home(message))
        elif route == "/export":
            path_text = form.get("path", [""])[0].strip()
            try:
                export_config(Path(path_text))
                message = f"Exported config to '{html.escape(path_text)}'."
            except Exception as exc:
                message = f"Error exporting config: {html.escape(str(exc))}."
            self.respond(self.render_config_home(message))
        elif route == "/import":
            path_text = form.get("path", [""])[0].strip()
            try:
                import_config(Path(path_text))
                message = f"Imported config from '{html.escape(path_text)}'."
            except Exception as exc:
                message = f"Error importing config: {html.escape(str(exc))}."
            self.respond(self.render_config_home(message))
        elif route == "/clear":
            clear_config()
            self.respond(self.render_config_home("Cleared all local config values."))
        else:
            self.respond(self.render_not_found(), status=404)

    def handle_api_get(self, route: str, query: dict):
        """Handle API GET requests."""
        try:
            if route == "/api/users":
                result, status = APIHandler.list_users()
            elif route.startswith("/api/users/"):
                user_id = route.split("/")[-1]
                result, status = APIHandler.get_user(user_id)
            elif route == "/api/conversations":
                result, status = {"error": "Use POST to create"}, 400
            elif route.startswith("/api/conversations/"):
                parts = route.split("/")
                conv_id = parts[2]
                if len(parts) > 3 and parts[3] == "messages":
                    result, status = APIHandler.get_messages(conv_id)
                else:
                    result, status = APIHandler.get_conversation(conv_id)
            elif route == "/api/documents":
                result, status = {"error": "Use POST to create"}, 400
            elif route.startswith("/api/documents/"):
                doc_id = route.split("/")[-1]
                result, status = APIHandler.get_document(doc_id)
            elif route == "/api/sheets":
                result, status = {"error": "Use POST to create"}, 400
            elif route.startswith("/api/sheets/"):
                sheet_id = route.split("/")[-1]
                result, status = APIHandler.get_sheet(sheet_id)
            else:
                result, status = {"error": "Not found"}, 404

            self.respond_json(result, status)
        except Exception as e:
            self.respond_json({"error": str(e)}, 500)

    def handle_api_post(self, route: str, data: str):
        """Handle API POST requests."""
        try:
            body = parse_json_body(data)

            if route == "/api/users":
                result, status = APIHandler.create_user(body)
            elif route == "/api/conversations":
                result, status = APIHandler.create_conversation(body)
            elif route.startswith("/api/conversations/") and route.endswith("/messages"):
                conv_id = route.split("/")[2]
                result, status = APIHandler.send_message(conv_id, body)
            elif route == "/api/documents":
                result, status = APIHandler.create_document(body)
            elif route == "/api/tasks":
                result, status = APIHandler.create_task(body)
            elif route == "/api/events":
                result, status = APIHandler.create_event(body)
            elif route == "/api/sheets":
                result, status = APIHandler.create_sheet(body)
            elif route == "/api/slides":
                result, status = APIHandler.create_presentation(body)
            elif route == "/api/bases":
                result, status = APIHandler.create_base(body)
            elif route == "/api/emails":
                result, status = APIHandler.send_email(body)
            elif route == "/api/meetings":
                result, status = APIHandler.create_meeting(body)
            else:
                result, status = {"error": "Not found"}, 404

            self.respond_json(result, status)
        except Exception as e:
            self.respond_json({"error": str(e)}, 500)

    def respond(self, body: bytes, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def respond_json(self, body: dict, status=200):
        content = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def render_home(self) -> bytes:
        body = [
            "<h1>Messenger App - All-in-One Platform</h1>",
            "<p>Like Feishu, QQ, or WeChat - with Messenger, Docs, Base, Sheets, Slides, Calendar, Mail, Tasks, Meetings & more.</p>",
            "<h2>Features</h2>",
            "<ul>",
            "<li><a href='/messenger'>💬 Messenger</a> - Chat and instant messaging</li>",
            "<li><a href='/docs'>📄 Docs</a> - Document management and collaboration</li>",
            "<li><a href='/tasks'>✓ Tasks</a> - Task and todo management</li>",
            "<li><a href='/calendar'>📅 Calendar</a> - Event scheduling and calendar</li>",
            "<li><a href='/sheets'>📊 Sheets</a> - Spreadsheet collaboration</li>",
            "<li><a href='/slides'>🎨 Slides</a> - Presentation creation</li>",
            "<li><a href='/config'>⚙️ Configuration</a> - API settings and configuration</li>",
            "</ul>",
            "<h2>API Endpoints</h2>",
            "<p>This application provides RESTful JSON API endpoints at <code>/api/*</code></p>",
        ]
        return self.render_page("Messenger App", "\n".join(body))

    def render_messenger(self) -> bytes:
        body = [
            "<h1>💬 Messenger</h1>",
            "<p>Chat, messaging, and real-time communication</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Conversation</a></li>",
            "<li><a href='#'>View Messages</a></li>",
            "<li><a href='#'>Send Message</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/conversations - Create a conversation",
            "GET /api/conversations/&lt;id&gt; - Get conversation",
            "GET /api/conversations/&lt;id&gt;/messages - Get messages",
            "POST /api/conversations/&lt;id&gt;/messages - Send message</pre>",
        ]
        return self.render_app_page("Messenger", "\n".join(body))

    def render_docs(self) -> bytes:
        body = [
            "<h1>📄 Docs</h1>",
            "<p>Create, edit, and share documents with rich formatting and collaboration</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Document</a></li>",
            "<li><a href='#'>Browse Documents</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/documents - Create document",
            "GET /api/documents/&lt;id&gt; - Get document",
            "PUT /api/documents/&lt;id&gt; - Update document</pre>",
        ]
        return self.render_app_page("Docs", "\n".join(body))

    def render_tasks(self) -> bytes:
        body = [
            "<h1>✓ Tasks</h1>",
            "<p>Manage tasks, todos, and project work items</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Task</a></li>",
            "<li><a href='#'>View My Tasks</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/tasks - Create task",
            "GET /api/users/&lt;id&gt;/tasks - Get user tasks",
            "PUT /api/tasks/&lt;id&gt; - Update task status</pre>",
        ]
        return self.render_app_page("Tasks", "\n".join(body))

    def render_calendar(self) -> bytes:
        body = [
            "<h1>📅 Calendar</h1>",
            "<p>Schedule events, meetings, and manage your calendar</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Event</a></li>",
            "<li><a href='#'>View Calendar</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/events - Create event",
            "GET /api/users/&lt;id&gt;/events - Get user events</pre>",
        ]
        return self.render_app_page("Calendar", "\n".join(body))

    def render_sheets(self) -> bytes:
        body = [
            "<h1>📊 Sheets</h1>",
            "<p>Create and collaborate on spreadsheets</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Sheet</a></li>",
            "<li><a href='#'>Browse Sheets</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/sheets - Create sheet",
            "GET /api/sheets/&lt;id&gt; - Get sheet</pre>",
        ]
        return self.render_app_page("Sheets", "\n".join(body))

    def render_slides(self) -> bytes:
        body = [
            "<h1>🎨 Slides</h1>",
            "<p>Create and present slideshows</p>",
            "<h2>Quick Actions</h2>",
            "<ul>",
            "<li><a href='#'>Create Presentation</a></li>",
            "<li><a href='#'>Browse Presentations</a></li>",
            "</ul>",
            "<h2>API Examples</h2>",
            "<pre>POST /api/slides - Create presentation",
            "GET /api/slides/&lt;id&gt; - Get presentation</pre>",
        ]
        return self.render_app_page("Slides", "\n".join(body))

    def render_config_home(self, message: str = "") -> bytes:
        body = [
            "<h1>⚙️ Configuration</h1>",
            "<p>Manage your API credentials and settings.</p>",
            self.render_nav(),
        ]
        if message:
            body.append(f"<p><strong>{message}</strong></p>")
        body.append("<h2>Quick actions</h2>")
        body.append("<ul>")
        body.append("<li><a href=\"/set\">Set config value</a></li>")
        body.append("<li><a href=\"/get\">Get config value</a></li>")
        body.append("<li><a href=\"/delete\">Delete config value</a></li>")
        body.append("<li><a href=\"/list\">List local config values</a></li>")
        body.append("<li><a href=\"/show\">Show config summary</a></li>")
        body.append("<li><a href=\"/validate\">Validate config</a></li>")
        body.append("<li><a href=\"/export\">Export config</a></li>")
        body.append("<li><a href=\"/import\">Import config</a></li>")
        body.append("<li><a href=\"/clear\">Clear local config</a></li>")
        body.append("</ul>")
        return self.render_page("Configuration", "\n".join(body))

    def render_nav(self) -> str:
        return (
            "<nav style='background: #f0f0f0; padding: 10px; margin-bottom: 20px;'>"
            "<a href=\"/config\">Config</a> | "
            "<a href=\"/list\">List</a> | "
            "<a href=\"/show\">Summary</a> | "
            "<a href=\"/validate\">Validate</a>"
            "</nav>"
        )

    def render_app_page(self, title: str, body: str) -> bytes:
        """Render an app page with navigation to all features."""
        nav = (
            "<nav style='background: #f0f0f0; padding: 10px; margin-bottom: 20px;'>"
            "<a href='/'>⌂ Home</a> | "
            "<a href='/messenger'>💬 Messenger</a> | "
            "<a href='/docs'>📄 Docs</a> | "
            "<a href='/tasks'>✓ Tasks</a> | "
            "<a href='/calendar'>📅 Calendar</a> | "
            "<a href='/sheets'>📊 Sheets</a> | "
            "<a href='/slides'>🎨 Slides</a> | "
            "<a href='/config'>⚙️ Config</a>"
            "</nav>"
        )
        return self.render_page(title, nav + body)

    def render_set_form(self) -> bytes:
        body = [
            "<h1>Set Config Value</h1>",
            self.render_nav(),
            "<form method='POST' action='/set'>",
            "<label>Key:<br><input name='key' required></label><br><br>",
            "<label>Value:<br><input name='value' required></label><br><br>",
            "<button type='submit'>Save</button>",
            "</form>",
        ]
        return self.render_page("Set Config", "\n".join(body))

    def render_get_form(self) -> bytes:
        body = [
            "<h1>Get Config Value</h1>",
            self.render_nav(),
            "<form method='POST' action='/get'>",
            "<label>Key:<br><input name='key' required></label><br><br>",
            "<button type='submit'>Fetch</button>",
            "</form>",
        ]
        return self.render_page("Get Config", "\n".join(body))

    def render_delete_form(self) -> bytes:
        body = [
            "<h1>Delete Config Value</h1>",
            self.render_nav(),
            "<form method='POST' action='/delete'>",
            "<label>Key:<br><input name='key' required></label><br><br>",
            "<button type='submit'>Delete</button>",
            "</form>",
        ]
        return self.render_page("Delete Config", "\n".join(body))

    def render_list(self) -> bytes:
        config = list_config_values()
        rows = ["<h1>Local Config Values</h1>", self.render_nav(), "<ul>"]
        if not config:
            rows.append("<li>No local config values stored.</li>")
        else:
            for key, value in sorted(config.items()):
                rows.append(f"<li>{html.escape(key)} = {html.escape(str(value))}</li>")
        rows.append("</ul>")
        return self.render_page("List Config", "\n".join(rows))

    def render_validate(self) -> bytes:
        valid, missing = validate_config()
        rows = ["<h1>Validate Configuration</h1>", self.render_nav()]
        if valid:
            rows.append("<p><strong>Configuration is valid.</strong></p>")
        else:
            rows.append("<p><strong>Missing required keys:</strong></p>")
            rows.append("<ul>")
            for key in missing:
                rows.append(f"<li>{html.escape(key)}</li>")
            rows.append("</ul>")
        return self.render_page("Validate Config", "\n".join(rows))

    def render_show(self) -> bytes:
        config = list_config_values()
        rows = ["<h1>Config Summary</h1>", self.render_nav()]
        rows.append(f"<p><strong>Config file:</strong> {html.escape(str(CONFIG_FILE))}</p>")
        rows.append("<p><strong>Local file exists:</strong> " + ("Yes" if CONFIG_FILE.exists() else "No") + "</p>")
        rows.append("<h2>Local config values</h2>")
        if not config:
            rows.append("<p>No local config values stored.</p>")
        else:
            rows.append("<ul>")
            for key, value in sorted(config.items()):
                rows.append(f"<li>{html.escape(key)} = {html.escape(str(value))}</li>")
            rows.append("</ul>")
        rows.append("<h2>Effective values</h2>")
        rows.append("<ul>")
        for key in sorted(set(list(config) + list(ENV_KEY_MAP))):
            value, source = self.resolve_effective(key)
            display = html.escape(str(value)) if value is not None else "<missing>"
            rows.append(f"<li>{html.escape(key)} = {display} ({html.escape(source)})</li>")
        rows.append("</ul>")
        return self.render_page("Config Summary", "\n".join(rows))

    def render_export_form(self) -> bytes:
        body = [
            "<h1>Export Config</h1>",
            self.render_nav(),
            "<form method='POST' action='/export'>",
            "<label>Destination path:<br><input name='path' required></label><br><br>",
            "<button type='submit'>Export</button>",
            "</form>",
        ]
        return self.render_page("Export Config", "\n".join(body))

    def render_import_form(self) -> bytes:
        body = [
            "<h1>Import Config</h1>",
            self.render_nav(),
            "<form method='POST' action='/import'>",
            "<label>Source path:<br><input name='path' required></label><br><br>",
            "<button type='submit'>Import</button>",
            "</form>",
        ]
        return self.render_page("Import Config", "\n".join(body))

    def render_clear_form(self) -> bytes:
        body = [
            "<h1>Clear Local Config</h1>",
            self.render_nav(),
            "<form method='POST' action='/clear'>",
            "<p>This will remove all local config values from the file.</p>",
            "<button type='submit'>Clear config</button>",
            "</form>",
        ]
        return self.render_page("Clear Config", "\n".join(body))

    def render_not_found(self) -> bytes:
        body = ["<h1>404 Not Found</h1>", self.render_nav(), "<p>The requested page was not found.</p>"]
        return self.render_page("Not Found", "\n".join(body))

    def resolve_effective(self, key: str):
        config = list_config_values()
        if key in config:
            return config[key], "local"
        env_name = ENV_KEY_MAP.get(key)
        if env_name:
            env_value = os.getenv(env_name)
            if env_value is not None:
                return env_value, f"env:{env_name}"
        return None, "missing"

    def render_page(self, title: str, body: str) -> bytes:
        page = f"""<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\">
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
  <title>{html.escape(title)}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif; margin: 0; background: #f5f5f5; }}
    .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
    header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 0; margin-bottom: 30px; }}
    header h1 {{ margin: 0; padding: 0 20px; }}
    nav {{ background: white; padding: 15px 20px; border-radius: 4px; margin-bottom: 20px; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
    nav a {{ display: inline-block; margin-right: 20px; text-decoration: none; color: #667eea; font-weight: 500; }}
    nav a:hover {{ color: #764ba2; }}
    h1 {{ color: #333; margin-top: 0; }}
    h2 {{ color: #555; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
    input, textarea {{ width: 100%; max-width: 400px; padding: 8px; border: 1px solid #ddd; border-radius: 4px; font-family: inherit; }}
    textarea {{ max-width: 100%; min-height: 100px; }}
    button {{ background: #667eea; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; font-weight: 600; }}
    button:hover {{ background: #764ba2; }}
    ul {{ line-height: 1.8; }}
    ul li {{ margin-bottom: 10px; }}
    ul li a {{ color: #667eea; text-decoration: none; }}
    ul li a:hover {{ text-decoration: underline; }}
    pre {{ background: #f0f0f0; padding: 15px; border-radius: 4px; overflow-x: auto; }}
    .success {{ color: green; font-weight: bold; }}
    .error {{ color: red; font-weight: bold; }}
  </style>
</head>
<body>
<header>
  <div class=\"container\">
    <h1>📱 Messenger App</h1>
    <p style=\"margin: 10px 0 0 0;\">All-in-one platform like Feishu, QQ, or WeChat</p>
  </div>
</header>
<div class=\"container\">
{body}
</div>
</body>
</html>"""
        return page.encode("utf-8")

    def log_message(self, format, *args):
        return


def run_server(host: str = HOST, port: int = PORT) -> int:
    server_address = (host, port)
    try:
        httpd = HTTPServer(server_address, LarkCliWebHandler)
    except OSError as exc:
        print(f"Failed to start web server: {exc}")
        return 1

    url = f"http://{host}:{port}/"
    print(f"Starting browser UI at {url}")
    try:
        webbrowser.open(url)
    except Exception:
        pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Shutting down the browser UI server.")
    finally:
        httpd.server_close()
    return 0
