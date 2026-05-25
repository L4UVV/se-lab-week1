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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="larkcli",
        description="Lark CLI config manager.",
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

    config_sub.add_parser("list", help="List all config values.")
    validate_parser = config_sub.add_parser("validate", help="Validate required config values.")
    validate_parser.add_argument(
        "--key",
        action="append",
        dest="required_keys",
        help="Additional required keys to validate.",
    )

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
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

    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
