"""
OhMyOpenCode Agent Config Manager
Flask web app to visualize and manage oh-my-opencode.json
"""

import json
import os
import re
import subprocess
import requests
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

CONFIG_PATH = os.path.expanduser("~/.config/opencode/oh-my-opencode.json")
MODEL_REQUIREMENTS_URL = "https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/src/shared/model-requirements.ts"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _strip_json_comments(text: str) -> str:
    """Remove single-line // comments from JSON (oh-my-opencode.json uses them)."""
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        # Remove // comments but not inside strings
        in_string = False
        result = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '"' and (i == 0 or line[i - 1] != "\\"):
                in_string = not in_string
            if not in_string and ch == "/" and i + 1 < len(line) and line[i + 1] == "/":
                break
            result.append(ch)
            i += 1
        cleaned.append("".join(result))
    return "\n".join(cleaned)


def read_config() -> dict:
    """Read and parse the oh-my-opencode.json config file (supports // comments)."""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        raw = f.read()
    return json.loads(_strip_json_comments(raw))


def write_config(data: dict) -> None:
    """Write config back to oh-my-opencode.json (comments are lost on rewrite)."""
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def get_available_models() -> list[str]:
    """Run `opencode models` and parse the output to get available model IDs."""
    try:
        result = subprocess.run(
            ["opencode", "models"],
            capture_output=True,
            text=True,
            timeout=30,
            shell=True,
        )
        output = result.stdout + result.stderr
        # Parse model IDs from the output - lines like "  provider/model-name"
        models = []
        for line in output.splitlines():
            line = line.strip()
            # Skip empty lines, headers, separators
            if not line or line.startswith("─") or line.startswith("="):
                continue
            # Model lines typically contain provider/model format
            if "/" in line:
                # Extract the model identifier (first token with /)
                parts = line.split()
                for part in parts:
                    if "/" in part and not part.startswith("http"):
                        models.append(part)
                        break
        return sorted(set(models))
    except Exception as e:
        return [f"Error: {e}"]


def fetch_model_requirements_ts() -> str:
    """Fetch the latest model-requirements.ts from GitHub."""
    resp = requests.get(MODEL_REQUIREMENTS_URL, timeout=15)
    resp.raise_for_status()
    return resp.text


def parse_model_requirements_ts(ts_content: str) -> dict:
    """
    Parse model-requirements.ts to extract AGENT_MODEL_REQUIREMENTS
    and CATEGORY_MODEL_REQUIREMENTS.
    Returns { agents: {...}, categories: {...} }
    """
    result = {"agents": {}, "categories": {}}

    # Extract AGENT_MODEL_REQUIREMENTS block
    agent_match = re.search(
        r"export const AGENT_MODEL_REQUIREMENTS.*?=\s*\{(.*?)\n\};",
        ts_content,
        re.DOTALL,
    )
    category_match = re.search(
        r"export const CATEGORY_MODEL_REQUIREMENTS.*?=\s*\{(.*?)\n\};",
        ts_content,
        re.DOTALL,
    )

    def parse_entries(block: str) -> dict:
        """Parse individual agent/category entries from a TS record block."""
        entries = {}
        # Match top-level entries at 2-space indent:
        # Both quoted ("sisyphus-junior": {) and unquoted (sisyphus: {)
        pattern = re.compile(
            r'^\s{2}(?:"([^"]+)"|([a-zA-Z_][\w-]*))\s*:\s*\{',
            re.MULTILINE,
        )
        for m in pattern.finditer(block):
            name = m.group(1) or m.group(2)
            # Skip known sub-property keys that also match
            if name in ("providers", "model", "variant", "fallbackChain"):
                continue
            # Find matching closing brace using brace counting
            start = m.end()
            depth = 1
            i = start
            while i < len(block) and depth > 0:
                if block[i] == "{":
                    depth += 1
                elif block[i] == "}":
                    depth -= 1
                i += 1
            body = block[start : i - 1]

            # Extract fallbackChain entries
            fallback_chain = []
            fb_pattern = re.compile(
                r'\{\s*providers:\s*\[(.*?)\],\s*model:\s*"([^"]+)"(?:,\s*variant:\s*"([^"]+)")?[,\s]*\}',
                re.DOTALL,
            )
            for fb in fb_pattern.finditer(body):
                providers_raw = fb.group(1)
                providers = re.findall(r'"([^"]+)"', providers_raw)
                entry = {
                    "providers": providers,
                    "model": fb.group(2),
                }
                if fb.group(3):
                    entry["variant"] = fb.group(3)
                fallback_chain.append(entry)

            # Extract optional fields
            entry_data: dict = {"fallbackChain": fallback_chain}

            variant_match = re.search(r'variant:\s*"([^"]+)"', body)
            # Only top-level variant (not inside fallbackChain)
            requires_model = re.search(r'requiresModel:\s*"([^"]+)"', body)
            requires_any = re.search(r"requiresAnyModel:\s*(true|false)", body)
            requires_provider = re.search(r"requiresProvider:\s*\[(.*?)\]", body)

            if requires_model:
                entry_data["requiresModel"] = requires_model.group(1)
            if requires_any:
                entry_data["requiresAnyModel"] = requires_any.group(1) == "true"
            if requires_provider:
                entry_data["requiresProvider"] = re.findall(
                    r'"([^"]+)"', requires_provider.group(1)
                )

            entries[name] = entry_data
        return entries

    if agent_match:
        result["agents"] = parse_entries(agent_match.group(1))
    if category_match:
        result["categories"] = parse_entries(category_match.group(1))

    return result


def call_llm(api_key: str, base_url: str, model_name: str, prompt: str) -> str:
    """Call an OpenAI-compatible LLM API."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    payload = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "max_tokens": 8192,
    }
    # Normalize base_url
    url = base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url += "/chat/completions"

    resp = requests.post(url, json=payload, headers=headers, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/config")
def api_config():
    """Return the current oh-my-opencode.json config."""
    try:
        cfg = read_config()
        return jsonify(cfg)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/config", methods=["POST"])
def api_config_save():
    """Save the entire config back."""
    try:
        data = request.get_json()
        write_config(data)
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/config/agent", methods=["POST"])
def api_update_agent():
    """Update a single agent's model (and optional fields)."""
    try:
        body = request.get_json()
        name = body["name"]
        model = body["model"]
        cfg = read_config()
        if "agents" not in cfg:
            cfg["agents"] = {}
        if name not in cfg["agents"]:
            cfg["agents"][name] = {}
        cfg["agents"][name]["model"] = model
        if "temperature" in body:
            cfg["agents"][name]["temperature"] = body["temperature"]
        if "variant" in body:
            cfg["agents"][name]["variant"] = body["variant"]
        elif "variant" in cfg["agents"][name]:
            del cfg["agents"][name]["variant"]
        write_config(cfg)
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/config/category", methods=["POST"])
def api_update_category():
    """Update a single category's model (and optional fields)."""
    try:
        body = request.get_json()
        name = body["name"]
        model = body["model"]
        cfg = read_config()
        if "categories" not in cfg:
            cfg["categories"] = {}
        if name not in cfg["categories"]:
            cfg["categories"][name] = {}
        cfg["categories"][name]["model"] = model
        if "variant" in body:
            cfg["categories"][name]["variant"] = body["variant"]
        elif "variant" in cfg["categories"][name]:
            del cfg["categories"][name]["variant"]
        write_config(cfg)
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/models")
def api_models():
    """Return available models from `opencode models`."""
    models = get_available_models()
    return jsonify(models)


@app.route("/api/model-requirements")
def api_model_requirements():
    """Fetch and parse model-requirements.ts from GitHub."""
    try:
        ts = fetch_model_requirements_ts()
        parsed = parse_model_requirements_ts(ts)
        return jsonify(parsed)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/llm-analyze", methods=["POST"])
def api_llm_analyze():
    """
    Use a user-configured LLM to analyze model-requirements.ts and
    return structured agent/category config recommendations.
    """
    result_text = ""
    try:
        body = request.get_json()
        api_key = body["api_key"]
        base_url = body["base_url"]
        model_name = body["model_name"]

        # Fetch the TS source
        ts_content = fetch_model_requirements_ts()

        prompt = f"""Analyze the following TypeScript source code which defines agent model requirements for the "oh-my-opencode" system.

For each agent and each category, extract:
1. The agent/category name
2. The default model (first entry in fallbackChain)
3. The full fallback order (list of model names in order)
4. The default variant (if any)
5. Any special requirements (requiresModel, requiresAnyModel, requiresProvider)

Return your answer as a JSON object with this exact structure:
{{
  "agents": {{
    "<agent_name>": {{
      "defaultModel": "<provider/model from first fallback entry>",
      "fallbackOrder": ["model1", "model2", ...],
      "variant": "<variant or null>",
      "description": "<brief description of this agent's role based on its name and model choices>",
      "requirements": "<any special requirements or null>"
    }}
  }},
  "categories": {{
    "<category_name>": {{
      "defaultModel": "<provider/model from first fallback entry>",
      "fallbackOrder": ["model1", "model2", ...],
      "variant": "<variant or null>",
      "description": "<brief description of this category's purpose>",
      "requirements": "<any special requirements or null>"
    }}
  }}
}}

IMPORTANT: Return ONLY the JSON object, no markdown formatting, no code fences, no explanation.

TypeScript source:
```
{ts_content}
```"""

        result_text = call_llm(api_key, base_url, model_name, prompt)

        # Try to parse JSON from response (handle markdown fences)
        json_text = result_text.strip()
        if json_text.startswith("```"):
            # Remove code fences
            lines = json_text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            json_text = "\n".join(lines)

        parsed = json.loads(json_text)
        return jsonify(parsed)
    except json.JSONDecodeError:
        return jsonify({"error": "LLM returned invalid JSON", "raw": result_text}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/apply-recommendations", methods=["POST"])
def api_apply_recommendations():
    """Apply LLM-generated recommendations to the config."""
    try:
        body = request.get_json()
        recommendations = body["recommendations"]
        available_models = body.get("available_models", [])

        cfg = read_config()

        if "agents" in recommendations:
            for agent_name, rec in recommendations["agents"].items():
                if agent_name not in cfg.get("agents", {}):
                    cfg.setdefault("agents", {})[agent_name] = {}
                # Try to find a matching available model
                default_model = rec.get("defaultModel", "")
                if available_models:
                    # Find best match from available models
                    matched = None
                    for am in available_models:
                        model_part = am.split("/")[-1] if "/" in am else am
                        if default_model and (
                            default_model in am or model_part in default_model
                        ):
                            matched = am
                            break
                    if matched:
                        default_model = matched
                if default_model:
                    cfg["agents"][agent_name]["model"] = default_model
                if rec.get("variant"):
                    cfg["agents"][agent_name]["variant"] = rec["variant"]

        if "categories" in recommendations:
            for cat_name, rec in recommendations["categories"].items():
                if cat_name not in cfg.get("categories", {}):
                    cfg.setdefault("categories", {})[cat_name] = {}
                default_model = rec.get("defaultModel", "")
                if available_models:
                    matched = None
                    for am in available_models:
                        model_part = am.split("/")[-1] if "/" in am else am
                        if default_model and (
                            default_model in am or model_part in default_model
                        ):
                            matched = am
                            break
                    if matched:
                        default_model = matched
                if default_model:
                    cfg["categories"][cat_name]["model"] = default_model
                if rec.get("variant"):
                    cfg["categories"][cat_name]["variant"] = rec["variant"]

        write_config(cfg)
        return jsonify({"ok": True, "config": cfg})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5555)
