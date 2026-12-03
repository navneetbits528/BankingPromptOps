from pathlib import Path
import yaml
from jinja2 import Environment, StrictUndefined

PROMPT_DIR = Path(__file__).parent / "prompts"
_env = Environment(undefined=StrictUndefined)
_env.filters["tojson"] = lambda value: __import__("json").dumps(value, ensure_ascii=False)

class PromptRegistry:
    def __init__(self, prompt_dir= PROMPT_DIR):
        self.prompt_dir = Path(prompt_dir)
        self._entries = {}
        for path in self.prompt_dir.glob("*.yaml"):
            item = yaml.safe_load(path.read_text(encoding="utf-8"))
            self._entries.setdefault(item["id"], {})[item["version"]] = item

    def list(self):
        return sorted((pid, sorted(versions)) for pid, versions in self._entries.items())

    def get(self, prompt_id, version=None, model=None):
        versions = self._entries[prompt_id]
        if version is None:
            version = sorted(versions, key=lambda v: tuple(int(x) for x in v.split(".")))[-1]
        entry = dict(versions[version])
        if model:
            entry["resolved_model_variant"] = entry["model_variants"].get(model, {})
        return entry

    def render(self, prompt_id, version=None, model=None, **variables):
        entry = self.get(prompt_id, version, model)
        return _env.from_string(entry["template"]).render(**variables)
