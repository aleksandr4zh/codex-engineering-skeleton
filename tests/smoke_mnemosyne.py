"""Opt-in real Mnemosyne MCP smoke test; run with its installed Windows venv Python."""
import asyncio
import os
import sys
import tomllib
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    root = Path(sys.argv[1]).resolve()
    cfg = tomllib.loads((root / '.codex/config.toml').read_text(encoding='utf-8'))['mcp_servers']['mnemosyne']
    params = StdioServerParameters(command=cfg['command'], args=cfg['args'], env={**os.environ, **cfg['env']})
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = {t.name for t in (await session.list_tools()).tools}
            assert {'mnemosyne_remember', 'mnemosyne_recall', 'mnemosyne_stats'} <= tools, tools
            result = await session.call_tool('mnemosyne_stats', {})
            # Accept SDK field aliases, but fail on missing/unknown status.
            payload = result.model_dump(by_alias=True) if hasattr(result, 'model_dump') else {}
            error = getattr(result, 'is_error', getattr(result, 'isError', payload.get('isError', payload.get('is_error'))))
            assert error is False, f'Unexpected MCP error status or response schema: {result!r}'
            print('Native Mnemosyne MCP handshake and stats: OK')


if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=120))
