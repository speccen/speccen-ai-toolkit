"""Configuration: where it is, and the folders next to it.

Resolution: --config <path>, else the SOFTWARE_FACTORY_CONFIG environment variable, else
./software-factory/config.json (relative to the working directory, e.g. an Orca bot's home).
The data sets, the dashboard and the publish clone live next to the config file.
"""
import json
import os

ENGINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXAMPLE = os.path.join(ENGINE, "config.example.json")
_path = None


def resolve(path=None):
    return os.path.abspath(path or os.environ.get("SOFTWARE_FACTORY_CONFIG")
                           or os.path.join(os.getcwd(), "software-factory", "config.json"))


def load(path=None):
    global _path
    _path = resolve(path)
    if not os.path.exists(_path):
        raise FileNotFoundError(f"config not found: {_path} (copy {EXAMPLE} there and fill it in)")
    with open(_path, encoding="utf-8") as f:
        return json.load(f)


def home():
    return os.path.dirname(_path or resolve())


def data_dir():
    return os.path.join(home(), "data")


def dashboard_dir():
    return os.path.join(home(), "dashboard")


def config_path():
    return _path or resolve()
