#!/usr/bin/env python3
"""Check the local plugin skeleton without connecting to remote services."""

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = REPOSITORY / "red-hat-guided-troubleshooting"
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
SKILLS_DIR = PACKAGE / "skills"
EXPECTED_SKILLS = {
    "guided-troubleshooting",
    "support-expert",
    "openshift-installation",
    "openshift-deployment",
}
ALLOWED_CATEGORIES = {
    "Business & Operations",
    "Communication",
    "Creativity",
    "Data & Analytics",
    "Developer Tools",
    "Education & Research",
    "Entertainment",
    "Finance",
    "Healthcare",
    "Other",
    "Productivity",
    "Scientific Research",
    "Security",
    "Travel",
}
errors = []


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(REPOSITORY)}: {exc}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"{path.relative_to(REPOSITORY)}: expected a JSON object")
        return {}
    return data


def check(condition, message):
    if not condition:
        errors.append(message)


manifest = read_json(PACKAGE / "plugin.json")
check(manifest.get("$schema") == PLUGIN_SCHEMA, "plugin.json: wrong or missing Agent Plugins 1.0 schema")
check(manifest.get("name") == PACKAGE.name, "plugin.json: name must match package directory")
check(bool(re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]{0,62}[a-z0-9])?", str(manifest.get("name", "")))) and
      "--" not in str(manifest.get("name", "")) and ".." not in str(manifest.get("name", "")),
      "plugin.json: name must be a valid lowercase plugin name no longer than 64 characters")
check(bool(re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", str(manifest.get("version", "")))),
      "plugin.json: version must be a strict major.minor.patch")
check(isinstance(manifest.get("description"), str) and bool(manifest.get("description", "").strip()),
      "plugin.json: description is required")
author = manifest.get("author")
check(isinstance(author, dict) and isinstance(author.get("name"), str) and bool(author.get("name", "").strip()),
      "plugin.json: author.name is required")
check(not any(key in manifest for key in ("skills", "mcpServers", "apps", "interface")),
      "plugin.json: portable components belong at fixed paths, not top level")
extensions = manifest.get("extensions")
check(isinstance(extensions, dict), "plugin.json: extensions must be an object")
openai_extension = extensions.get("com.openai", {}) if isinstance(extensions, dict) else {}
check(isinstance(openai_extension, dict), "plugin.json: extensions.com.openai must be an object")
interface = openai_extension.get("interface", {}) if isinstance(openai_extension, dict) else {}
check(isinstance(interface, dict), "plugin.json: extensions.com.openai.interface must be an object")
if not isinstance(interface, dict):
    interface = {}
for field in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
    check(isinstance(interface.get(field), str) and bool(interface.get(field, "").strip()),
          f"plugin.json: interface.{field} must be a nonblank string")
check(isinstance(interface.get("shortDescription"), str) and len(interface.get("shortDescription", "")) <= 30,
      "plugin.json: interface.shortDescription must be at most 30 characters")
check(isinstance(interface.get("category"), str) and interface.get("category") in ALLOWED_CATEGORIES,
      "plugin.json: interface.category must use a supported category title")
capabilities = interface.get("capabilities")
check(isinstance(capabilities, list) and all(isinstance(item, str) and item.strip() for item in capabilities),
      "plugin.json: interface.capabilities must be an array of nonblank strings")
prompts = interface.get("defaultPrompt")
if isinstance(prompts, str):
    prompts = [prompts]
check(isinstance(prompts, list) and 1 <= len(prompts) <= 3 and
      all(isinstance(item, str) and item.strip() and "\n" not in item and len(item) <= 128 for item in prompts),
      "plugin.json: interface.defaultPrompt must contain one to three single-line prompts of at most 128 characters")

mcp = read_json(PACKAGE / "mcp.json")
check(mcp.get("$schema") == MCP_SCHEMA, "mcp.json: wrong or missing Agent Plugins 1.0 schema")
servers = mcp.get("mcpServers")
check(isinstance(servers, dict) and set(servers) == {"knowledge-search", "atlassian", "support"},
      "mcp.json: expected knowledge-search, atlassian, and support servers")
placeholder_servers = []
if isinstance(servers, dict):
    for name, server in servers.items():
        if not isinstance(server, dict):
            errors.append(f"mcp.json: {name} must be an object")
            continue
        check(server.get("type") == "streamable-http", f"mcp.json: {name} must use streamable-http")
        url = server.get("url")
        parsed = urlsplit(url) if isinstance(url, str) else None
        check(bool(parsed and parsed.scheme == "https" and parsed.netloc and not parsed.username and not parsed.password),
              f"mcp.json: {name} needs an HTTPS URL without embedded credentials")
        headers = server.get("headers", {})
        check(isinstance(headers, dict) and all(
            isinstance(key, str) and isinstance(value, str) for key, value in headers.items()
        ), f"mcp.json: {name} headers must be a string-to-string map")
        if isinstance(headers, dict):
            for header_name, header_value in headers.items():
                if not isinstance(header_name, str) or not isinstance(header_value, str):
                    continue
                sensitive_name = any(term in header_name.lower() for term in
                                     ("authorization", "cookie", "token", "secret", "password", "api-key"))
                sensitive_value = header_value.lower().startswith(("bearer ", "basic "))
                check(not sensitive_name and not sensitive_value,
                      f"mcp.json: {name} must not contain credential header {header_name}")
        check("env" not in server, f"mcp.json: {name} must not package environment values")
        if parsed and parsed.hostname and parsed.hostname.endswith(".example.invalid"):
            placeholder_servers.append(name)

package_workspace_directories = sorted(
    directory.name
    for directory in SKILLS_DIR.iterdir()
    if directory.is_dir() and directory.name.endswith("-workspace")
) if SKILLS_DIR.is_dir() else []
check(not package_workspace_directories,
      "skills/: evaluation workspace directories must be stored outside the portable package: " +
      ", ".join(package_workspace_directories))

skill_directories = {
    directory.name
    for directory in SKILLS_DIR.iterdir()
    if directory.is_dir() and (directory / "SKILL.md").is_file()
} if SKILLS_DIR.is_dir() else set()
check(skill_directories == EXPECTED_SKILLS,
      "skills/: expected the troubleshooting coordinator, support expert, and two OpenShift adapters")
for skill_name in sorted(EXPECTED_SKILLS):
    skill_path = SKILLS_DIR / skill_name / "SKILL.md"
    try:
        skill_text = skill_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{skill_path.relative_to(REPOSITORY)}: {exc}")
        continue
    match = re.match(r"\A---\n(.*?)\n---\n", skill_text, re.DOTALL)
    if not match:
        errors.append(f"{skill_path.relative_to(REPOSITORY)}: missing YAML frontmatter delimiters")
    else:
        fields = {}
        for line in match.group(1).splitlines():
            pair = re.fullmatch(r"([a-z_]+): ([^\n]+)", line)
            if not pair or pair.group(1) in fields:
                errors.append(f"{skill_path.relative_to(REPOSITORY)}: invalid or duplicate frontmatter line: {line}")
            else:
                fields[pair.group(1)] = pair.group(2)
        check(fields.get("name") == skill_name,
              f"{skill_path.relative_to(REPOSITORY)}: skill name must match its directory")
        check(bool(fields.get("description", "").strip()),
              f"{skill_path.relative_to(REPOSITORY)}: description is required")
    check(len(skill_text.encode("utf-8")) <= 1024 * 1024,
          f"{skill_path.relative_to(REPOSITORY)}: file exceeds 1 MiB")

for skill_name in sorted(EXPECTED_SKILLS):
    skill_dir = SKILLS_DIR / skill_name
    for markdown_path in sorted(skill_dir.rglob("*.md")):
        try:
            markdown_text = markdown_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"{markdown_path.relative_to(REPOSITORY)}: {exc}")
            continue
        for target in re.findall(r"\]\(([^)]+)\)", markdown_text):
            if target.startswith(("https://", "http://", "mailto:")) or target.startswith("#"):
                continue
            target_path = (markdown_path.parent / target.split("#", 1)[0]).resolve()
            check(target_path.is_relative_to(PACKAGE.resolve()) and target_path.is_file(),
                  f"{markdown_path.relative_to(REPOSITORY)}: relative reference does not resolve inside the package: {target}")

if errors:
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    sys.exit(1)

print("Plugin manifest, MCP template, skill frontmatter, and references: valid")
if placeholder_servers:
    print("Connection pending: replace placeholder URLs for " + ", ".join(placeholder_servers))
else:
    print("No placeholder MCP URLs remain; verify authentication and tool discovery in Codex")
