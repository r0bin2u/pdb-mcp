# pdb-mcp

Query the [RCSB Protein Data Bank](https://www.rcsb.org/) from any [Model Context Protocol](https://modelcontextprotocol.io/) client — Claude Desktop, Claude Code, or anything else that speaks MCP.

## Features

- [x] `get_structure_summary` — title, experimental method, resolution, deposition date, authors
- [x] `get_chain_info` — polymer chains with type, length, and one-letter sequence
- [x] `download_pdb_file` — raw `.pdb` coordinate file as text
- [ ] BLAST-against-PDB sequence search
- [ ] Ligand / small-molecule lookups
- [ ] Structure superposition

No API key required. The RCSB data API is public and keyless.

## Quick Start

### Install

```bash
pipx install pdb-mcp
# or
uv tool install pdb-mcp
```

### Claude Desktop

Add to `claude_desktop_config.json` (macOS: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`):

```json
{
  "mcpServers": {
    "pdb": {
      "command": "pdb-mcp"
    }
  }
}
```

Restart Claude Desktop. The PDB tools should appear in the tools menu.

### Claude Code

```bash
claude mcp add pdb pdb-mcp
```

### Run from source

```bash
git clone https://github.com/r0bin2u/pdb-mcp && cd pdb-mcp
uv sync
uv run pdb-mcp
```

## Example Prompts

Paste any of these into a chat with an MCP-connected client:

- *"Use the PDB tools to summarize 6M0J. What's its resolution and who deposited it?"*
- *"Show me the chains and sequences of 1CRN."*
- *"Download the raw PDB file for 7KDT and count how many ATOM records it has."*

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
```

Interactive debugging with the MCP Inspector:

```bash
npx @modelcontextprotocol/inspector uv run pdb-mcp
```

## Roadmap

See [Features](#features). Issues and PRs welcome.

## Credits

- [RCSB PDB](https://www.rcsb.org/) for free, public access to structural biology data. Please cite them when using results from this tool in academic work: Berman, H.M. et al. *The Protein Data Bank*. Nucleic Acids Res. 28, 235–242 (2000).
- [FastMCP](https://github.com/modelcontextprotocol/python-sdk) for the Python MCP SDK.

## License

MIT — see [LICENSE](LICENSE).
