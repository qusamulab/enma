"""Thin per-subcommand handlers the CLI routes to.

Each module here implements one ``enma`` subcommand and may import the frida
runtime or optional heavy dependencies. They sit below ``cli`` and above
``core`` in the dependency arrow ``cli -> commands -> core``; nothing in
``core`` may import from this package.
"""
