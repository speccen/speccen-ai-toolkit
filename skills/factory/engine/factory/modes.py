"""The run modes of speccen, and the mode a bundle ran in.

The names are those of the governing skill (skills/sdd/sdd-governing-workflow/SKILL.md, Configuration).
Bundles written before version 6 of its configuration still carry the old names: `gated` is now
`interactive`; `autonomous` kept its name, and the `stops` setting that went with it is gone.
"""
import re

MODES = ("interactive", "guided", "supervised", "autonomous", "factory")  # most to least Architect presence
DEFAULT = "interactive"
_MODE = re.compile(r"^mode:[ \t]*([^\s#]+)", re.MULTILINE)  # top level only: a run has one mode


def _read(config_text):
    """The mode a config file sets, or None. Whatever is not a current mode, `gated` included, is interactive."""
    found = _MODE.search(config_text)
    if not found or found.group(1) == "inherit":
        return None
    return found.group(1) if found.group(1) in MODES else DEFAULT


def resolve(bundle_config, project_config=""):
    """The mode of a bundle: from its own config file, else the project's, else interactive."""
    return _read(bundle_config) or _read(project_config) or DEFAULT
