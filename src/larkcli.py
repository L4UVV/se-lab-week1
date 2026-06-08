import argparse
import json
import os
import sys
from pathlib import Path

CONFIG_DIR = Path.home() / ".larkcli"
CONFIG_FILE = CONFIG_DIR / "config.json"
REQUIRED_KEYS = ["app_id", "app_secret"]
ENV_KEY_MAP = {
    "app_id": "LARK_APP_ID",
    "app_secret": "LARK_APP_SECRET",
    "tenant_access_token": "LARK_TENANT_ACCESS_TOKEN",
}


def ensure_config_dir() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def get_config_file_path() -> Path:
    return CONFIG_FILE


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Config file is invalid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Config file must contain a JSON object")

    return data


def save_config(config: dict) -> None:
    ensure_config_dir()
    with CONFIG_FILE.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")


def set_config_value(key: str, value: str) -> None:
    config = load_config()
    config[key] = value
    save_config(config)


def get_config_value(key: str):
    config = load_config()
    if key in config:
        return config[key]

    env_name = ENV_KEY_MAP.get(key)
    if env_name:
        return os.getenv(env_name)

    return None


def delete_config_value(key: str) -> bool:
    config = load_config()
    if key not in config:
        return False

    del config[key]
    save_config(config)
    return True


def list_config_values() -> dict:
    return load_config()


def clear_config() -> None:
    save_config({})


def export_config(export_path: Path) -> None:
    config = load_config()
    if not config:
        raise ValueError("No local config values to export.")

    export_path.parent.mkdir(parents=True, exist_ok=True)
    with export_path.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")


def import_config(import_path: Path) -> None:
    if not Path(import_path).exists():
        raise FileNotFoundError(f"Import file '{import_path}' not found.")

    with Path(import_path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("Imported file must contain a JSON object.")

    save_config(data)


def validate_config(required_keys=None) -> tuple[bool, list[str]]:
    if required_keys is None:
        required_keys = REQUIRED_KEYS

    config = load_config()
    missing = []
    for key in required_keys:
        if key in config:
            continue
        env_name = ENV_KEY_MAP.get(key)
        if env_name and os.getenv(env_name):
            continue
        missing.append(key)

    return (len(missing) == 0, missing)


def get_effective_value(key: str) -> tuple[str | None, str]:
    config = load_config()
    if key in config:
        return config[key], "local"

    env_name = ENV_KEY_MAP.get(key)
    if env_name:
        value = os.getenv(env_name)
        if value is not None:
            return value, f"env:{env_name}"

    return None, "missing"


def print_config_summary() -> None:
    print(f"Config file: {CONFIG_FILE}")
    if CONFIG_FILE.exists():
        print("Local configuration file is present.")
    else:
        print("Local configuration file not found. Values may still be available from environment variables.")

    config = load_config()
    if not config:
        print("No local config values stored.")
    else:
        print("Local config values:")
        for key, value in sorted(config.items()):
            print(f"  - {key} = {value}")

    print("Effective values:")
    for key in sorted(set(list(config) + list(ENV_KEY_MAP))):
        value, source = get_effective_value(key)
        display = value if value is not None else "<missing>"
        print(f"  - {key} = {display} ({source})")

    valid, missing = validate_config()
    if valid:
        print("Configuration is valid for required keys.")
    else:
        print("Configuration is missing required keys:")
        for key in missing:
            print(f"    - {key}")


def interactive_ui() -> int:
    menu = [
        "1) Set config value",
        "2) Get config value",
        "3) List local config values",
        "4) Delete config value",
        "5) Validate config",
        "6) Show config summary",
        "7) Export config to file",
        "8) Import config from file",
        "9) Clear local config",
        "0) Exit",
    ]
    print("Lark CLI Interactive Config UI")
    print("Enter the number of the action you want to perform.")

    while True:
        print("\nAvailable actions:")
        for item in menu:
            print(item)

        choice = input("Choice: ").strip()
        if choice in {"0", "exit", "quit"}:
            print("Exiting interactive UI.")
            return 0

        if choice in {"1", "set"}:
            key = input("Key: ").strip()
            value = input("Value: ").strip()
            set_config_value(key, value)
            print(f"Saved config '{key}'.")
            continue

        if choice in {"2", "get"}:
            key = input("Key: ").strip()
            value = get_config_value(key)
            if value is None:
                print(f"Config key '{key}' not found.")
            else:
                print(value)
            continue

        if choice in {"3", "list"}:
            config = list_config_values()
            if not config:
                print("No configured values.")
            else:
                for key, value in sorted(config.items()):
                    print(f"{key}={value}")
            continue

        if choice in {"4", "delete"}:
            key = input("Key: ").strip()
            if delete_config_value(key):
                print(f"Deleted config '{key}'.")
            else:
                print(f"Config key '{key}' not found.")
            continue

        if choice in {"5", "validate"}:
            valid, missing = validate_config()
            if valid:
                print("Configuration is valid.")
            else:
                print("Missing config keys:")
                for key in missing:
                    print(f"  - {key}")
            continue

        if choice in {"6", "show"}:
            print_config_summary()
            continue

        if choice in {"7", "export"}:
            path_text = input("Export path: ").strip()
            try:
                export_config(Path(path_text))
                print(f"Exported config to '{path_text}'.")
            except (ValueError, OSError) as exc:
                print(f"Error: {exc}")
            continue

        if choice in {"8", "import"}:
            path_text = input("Import path: ").strip()
            try:
                import_config(Path(path_text))
                print(f"Imported config from '{path_text}'.")
            except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
                print(f"Error: {exc}")
            continue

        if choice in {"9", "clear"}:
            clear_config()
            print("Cleared all local config values.")
            continue

        print("Invalid choice. Please select one of the options above.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="larkcli",
        description="Messenger App - All-in-one collaboration platform.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    config_parser = subparsers.add_parser("config", help="Manage local Lark CLI config.")
    config_sub = config_parser.add_subparsers(dest="subcommand", required=True)

    set_parser = config_sub.add_parser("set", help="Set a config value.")
    set_parser.add_argument("key", help="Config entry name.")
    set_parser.add_argument("value", help="Config entry value.")

    get_parser = config_sub.add_parser("get", help="Get a config value.")
    get_parser.add_argument("key", help="Config entry name.")

    delete_parser = config_sub.add_parser("delete", help="Delete a config value.")
    delete_parser.add_argument("key", help="Config entry name.")

    config_sub.add_parser("list", help="List all local config values.")
    config_sub.add_parser("show", help="Show config path and effective values.")
    config_sub.add_parser("clear", help="Clear all local config values.")

    export_parser = config_sub.add_parser("export", help="Export local config to a JSON file.")
    export_parser.add_argument("path", help="Destination file path.")

    import_parser = config_sub.add_parser("import", help="Import config from a JSON file.")
    import_parser.add_argument("path", help="Source file path.")

    validate_parser = config_sub.add_parser("validate", help="Validate required config values.")
    validate_parser.add_argument(
        "--key",
        action="append",
        dest="required_keys",
        help="Additional required keys to validate.",
    )

    # Messenger/Chat commands
    messenger_parser = subparsers.add_parser("messenger", help="Messenger and chat operations.")
    messenger_sub = messenger_parser.add_subparsers(dest="subcommand")
    messenger_sub.add_parser("list-conversations", help="List conversations.")
    conv_parser = messenger_sub.add_parser("create-conversation", help="Create a new conversation.")
    conv_parser.add_argument("name", help="Conversation name.")
    conv_parser.add_argument("--participants", nargs="+", help="Participant IDs.")

    # Document commands
    docs_parser = subparsers.add_parser("docs", help="Document management operations.")
    docs_sub = docs_parser.add_subparsers(dest="subcommand")
    create_doc = docs_sub.add_parser("create", help="Create a new document.")
    create_doc.add_argument("title", help="Document title.")
    create_doc.add_argument("--owner", help="Owner ID.")

    # Task commands
    tasks_parser = subparsers.add_parser("tasks", help="Task management operations.")
    tasks_sub = tasks_parser.add_subparsers(dest="subcommand")
    create_task = tasks_sub.add_parser("create", help="Create a new task.")
    create_task.add_argument("title", help="Task title.")
    create_task.add_argument("--assignee", help="Assignee ID.")

    # Calendar commands
    calendar_parser = subparsers.add_parser("calendar", help="Calendar and event operations.")
    calendar_sub = calendar_parser.add_subparsers(dest="subcommand")
    create_event = calendar_sub.add_parser("create-event", help="Create a calendar event.")
    create_event.add_argument("title", help="Event title.")
    create_event.add_argument("--start", help="Start time (ISO format).")
    create_event.add_argument("--end", help="End time (ISO format).")

    # Sheet commands
    sheets_parser = subparsers.add_parser("sheets", help="Spreadsheet operations.")
    sheets_sub = sheets_parser.add_subparsers(dest="subcommand")
    create_sheet = sheets_sub.add_parser("create", help="Create a new spreadsheet.")
    create_sheet.add_argument("title", help="Sheet title.")
    create_sheet.add_argument("--owner", help="Owner ID.")

    # User commands
    users_parser = subparsers.add_parser("users", help="User management operations.")
    users_sub = users_parser.add_subparsers(dest="subcommand")
    create_user = users_sub.add_parser("create", help="Create a new user.")
    create_user.add_argument("name", help="User name.")
    create_user.add_argument("email", help="User email.")

    # UI and server commands
    subparsers.add_parser("ui", help="Open interactive Lark CLI config user interface.")
    subparsers.add_parser("serve", help="Start the browser-based app server.")

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "ui":
            return interactive_ui()

        if args.command == "serve":
            from .webapp import run_server

            return run_server()

        if args.command == "config":
            if args.subcommand == "set":
                set_config_value(args.key, args.value)
                print(f"Saved config '{args.key}'.")
                return 0

            if args.subcommand == "get":
                value = get_config_value(args.key)
                if value is None:
                    print(f"Config key '{args.key}' not found.")
                    return 1
                print(value)
                return 0

            if args.subcommand == "delete":
                removed = delete_config_value(args.key)
                if not removed:
                    print(f"Config key '{args.key}' not found.")
                    return 1
                print(f"Deleted config '{args.key}'.")
                return 0

            if args.subcommand == "list":
                config = list_config_values()
                if not config:
                    print("No configured values.")
                    return 0
                for key, value in sorted(config.items()):
                    print(f"{key}={value}")
                return 0

            if args.subcommand == "show":
                print_config_summary()
                return 0

            if args.subcommand == "clear":
                clear_config()
                print("Cleared all local config values.")
                return 0

            if args.subcommand == "export":
                export_config(Path(args.path))
                print(f"Exported config to '{args.path}'.")
                return 0

            if args.subcommand == "import":
                import_config(Path(args.path))
                print(f"Imported config from '{args.path}'.")
                return 0

            if args.subcommand == "validate":
                required_keys = REQUIRED_KEYS.copy()
                if args.required_keys:
                    required_keys.extend(args.required_keys)
                valid, missing = validate_config(required_keys=required_keys)
                if valid:
                    print("Configuration is valid.")
                    return 0
                print("Missing config keys:")
                for key in missing:
                    print(f"  - {key}")
                return 1

        # Messenger commands
        if args.command == "messenger":
            from .services import MessengerService

            if args.subcommand == "create-conversation":
                conv = MessengerService.create_conversation(
                    args.name, args.participants or []
                )
                print(f"Created conversation: {conv.id}")
                return 0

        # Document commands
        if args.command == "docs":
            from .services import DocumentService

            if args.subcommand == "create":
                doc = DocumentService.create_document(args.title, args.owner or "")
                print(f"Created document: {doc.id}")
                return 0

        # Task commands
        if args.command == "tasks":
            from .services import TaskService

            if args.subcommand == "create":
                task = TaskService.create_task(args.title, assignee_id=args.assignee)
                print(f"Created task: {task.id}")
                return 0

        # Calendar commands
        if args.command == "calendar":
            from .services import CalendarService
            from datetime import datetime

            if args.subcommand == "create-event":
                start = datetime.fromisoformat(args.start) if args.start else datetime.now()
                end = datetime.fromisoformat(args.end) if args.end else datetime.now()
                event = CalendarService.create_event(args.title, "", start, end)
                print(f"Created event: {event.id}")
                return 0

        # Sheet commands
        if args.command == "sheets":
            from .services import SheetService

            if args.subcommand == "create":
                sheet = SheetService.create_sheet(args.title, args.owner or "")
                print(f"Created sheet: {sheet.id}")
                return 0

        # User commands
        if args.command == "users":
            from .services import UserService

            if args.subcommand == "create":
                user = UserService.create_user(args.name, args.email)
                print(f"Created user: {user.id}")
                return 0

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"OS error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
