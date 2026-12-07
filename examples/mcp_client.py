#!/usr/bin/env python3
# Copyright 2026 The qnx-mcp authors
# SPDX-License-Identifier: Apache-2.0
"""Call one qnx-mcp tool without a coding agent and print its result as JSON.

    python examples/mcp_client.py --list
    python examples/mcp_client.py target_create name=cl1
    python examples/mcp_client.py deploy_and_run target=cl1 binary=$PWD/sensor/sensor 'args=["/tmp/sensor/samples.csv"]'

Each NAME=VALUE becomes one argument of the tool. VALUE is read as JSON when it parses as JSON
(numbers, true and false, lists, objects) and as a plain string otherwise.

The client starts the qnx-mcp server that sits next to this Python interpreter (or the one in
$QNX_MCP_SERVER) over stdio, with this shell's environment, so the QNX_MCP_* settings and the SDP
apply exactly as they would for an agent. No model is involved. The exit status is 1 when the tool
reports an error, 0 otherwise.
"""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def parse(pairs):
    args = {}
    for pair in pairs:
        key, sep, value = pair.partition("=")
        if not sep or not key:
            sys.exit(f"argument {pair!r} is not NAME=VALUE")
        try:
            args[key] = json.loads(value)
        except ValueError:
            args[key] = value
    return args


async def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    server = os.environ.get("QNX_MCP_SERVER") or os.path.join(os.path.dirname(sys.executable), "qnx-mcp")
    params = StdioServerParameters(command=server, args=[], env=dict(os.environ))
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            if argv[0] == "--list":
                tools = await session.list_tools()
                names = sorted(tool.name for tool in tools.tools)
                print(f"{len(names)} tools: {', '.join(names)}")
                return 0
            result = await session.call_tool(argv[0], parse(argv[1:]), read_timeout_seconds=1500)
            data = result.structured_content
            if data is None:
                data = [getattr(item, "text", None) for item in result.content]
            print(json.dumps(data, indent=1))
            return 1 if result.is_error else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
