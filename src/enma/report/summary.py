"""Allow only fixed labels and non-negative integer counts in the summary."""

from __future__ import annotations

# Paths point to counts, never arbitrary text or dictionary keys from the input.
_COUNT_FIELDS = {
    "HTTP requests": "http.requests",
    "SQLite ops": "sqlite.total_ops",
    "File I/O ops": "fileio.total_ops",
    "Binder events": "binder.total",
    "Protobuf messages": "protobuf.total",
    "dlopen loads": "dlopen.total_loads",
    "Coverage blocks": "coverage.total_blocks",
    "IL2CPP methods": "il2cpp.methods",
    "JNI mappings": "jni.total_mappings",
    "Crypto keys": "crypto.hook_keys.total",
    "AssetBundles": "assets.count",
    "Mono DLLs": "mono.count",
    "UE4 classes": "ue4.sdk.classes",
    "UE4 BP calls": "ue4.blueprint_trace.total_calls",
    "Anti-tamper events": "anti_tamper.total_bypasses",
    "Integrity events": "safetynet.total",
}

_LIST_FIELDS = {
    "TLS hosts": "tls.unique_hosts",
    "iOS modules": "ios_app.modules",
    "DEX files": "dex.files",
}


def _lookup(report: dict, path: str) -> object:
    value: object = report
    for key in path.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value


def summary_counts(report: dict) -> dict[str, int]:
    """Omit missing or malformed counts, preserving an explicit zero."""
    counts: dict[str, int] = {}
    for label, path in _COUNT_FIELDS.items():
        value = _lookup(report, path)
        # JSON booleans are also instances of int in Python.
        if type(value) is int and value >= 0:
            counts[label] = value

    for label, path in _LIST_FIELDS.items():
        items = _lookup(report, path)
        if isinstance(items, list):
            counts[label] = len(items)

    libraries = report.get("native_strings")
    if isinstance(libraries, dict) and all(isinstance(v, list) for v in libraries.values()):
        counts["Native strings"] = sum(len(v) for v in libraries.values())
    return counts
