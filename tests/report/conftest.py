"""Sample offline report used by the HTML and file tests."""

from __future__ import annotations

import pytest


@pytest.fixture
def sample_report() -> dict:
    """One entry per _RENDERERS key, plus one unknown key for the generic path."""
    return {
        "dump_dir": "/tmp/dump",
        "tool_versions": {"jadx": None, "apktool": None},
        "ios_app": {"bundle_id": "org.example.app", "modules": [{"name": "Example"}]},
        "dex": {
            "files": ["classes.dex"],
            "jadx": {"java_files": 12},
            "obfuscation": {"obfRatioPct": 73, "verdict": "heavily obfuscated"},
        },
        "il2cpp": {
            "methods": 2,
            "fields": 1,
            "interesting_methods": [{"Name": "GetToken", "Signature": "()", "Address": "0x1"}],
        },
        "jni": {"total_mappings": 3, "by_module": {"libfoo.so": 2, "libbar.so": 1}},
        "crypto": {"hook_keys": {"total": 2, "by_algorithm": {"AES": 2}}, "heap_key_candidates": 1},
        "tls": {"connections": 2, "unique_hosts": ["api.example.com"]},
        "native_strings": {"libfoo.so": ["https://api.example.com/v1"]},
        "assets": {"count": 1, "total_bytes": 1024, "files": ["a.unity3d"]},
        "http": {"requests": 1, "unique_hosts": ["api.example.com"]},
        "sqlite": {"total_ops": 2, "by_op": {"exec": 2}},
        "binder": {"total": 1, "by_type": {"transact": 1}},
        "coverage": {"total_blocks": 99, "top_modules": {"libfoo.so": 99}},
        "dlopen": {"total_loads": 1, "unique_libs": ["/system/lib64/libc.so"]},
        "protobuf": {"total": 1, "by_direction": {"send": 1}},
        "anti_tamper": {"total_bypasses": 1, "bypasses": ["signature-check"]},
        "safetynet": {"total": 1, "by_type": {"attest": 1}},
        "fileio": {"total_ops": 1, "unique_paths": ["/data/data/x/f"]},
        "mono": {"count": 1, "files": ["Assembly-CSharp.dll"]},
        "ue4": {
            "sdk": {
                "classes": 1,
                "functions": 2,
                "class_names": ["AActor"],
                "function_names": ["Tick"],
                "total_objects": 3,
                "total_names": 4,
            },
            "pak_files": [{"path": "/x/a.pak"}],
            "blueprint_trace": {"total_calls": 5, "capped": False, "top_functions": {"Tick": 5}},
        },
        "totally_unknown_section": {"nested": {"a": 1}},
    }
