"""Value and filter types shared by the ``mempatch`` parser and the ``memscan`` REPL.

Kept in ``core`` so ``cli`` can reference it when building ``--help`` without
importing the frida-dependent ``enma.commands.mem`` module.
"""

from __future__ import annotations

from typing import Final

# Fixed-width integer and floating-point widths accepted for reads and writes.
NUMERIC_TYPES: Final[tuple[str, ...]] = (
    "int8",
    "int16",
    "int32",
    "int64",
    "uint8",
    "uint16",
    "uint32",
    "uint64",
    "float",
    "double",
)

# memscan also accepts a raw byte-pattern search; mempatch does not.
SCAN_TYPES: Final[tuple[str, ...]] = (*NUMERIC_TYPES, "bytes")

# memscan filter operators for narrowing a previous scan.
FILTER_TYPES: Final[tuple[str, ...]] = (
    "eq",
    "ne",
    "gt",
    "lt",
    "gte",
    "lte",
    "changed",
    "unchanged",
)
