"""MCP server exposing the RCSB Protein Data Bank."""
from __future__ import annotations

import httpx
from mcp.server.fastmcp import FastMCP

PDB_API = "https://data.rcsb.org/rest/v1/core"
FILES_API = "https://files.rcsb.org/download"
MAX_PDB_BYTES = 5 * 1024 * 1024

mcp = FastMCP("pdb-mcp")


def _normalize_pdb_id(pdb_id: str) -> str:
    pid = pdb_id.strip().upper()
    if len(pid) != 4 or not pid.isalnum():
        raise ValueError(f"Invalid PDB ID {pdb_id!r}: expected a 4-character alphanumeric code.")
    return pid


@mcp.tool()
async def get_structure_summary(pdb_id: str) -> dict:
    """Get metadata for a PDB entry: title, method, resolution, deposition date, authors.

    Args:
        pdb_id: 4-character PDB ID, e.g. "1CRN", "6M0J".
    """
    pid = _normalize_pdb_id(pdb_id)
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(f"{PDB_API}/entry/{pid}")
        r.raise_for_status()
        data = r.json()
    return {
        "pdb_id": pid,
        "title": data.get("struct", {}).get("title"),
        "method": (data.get("exptl") or [{}])[0].get("method"),
        "resolution": data.get("rcsb_entry_info", {}).get("resolution_combined"),
        "deposited": data.get("rcsb_accession_info", {}).get("deposit_date"),
        "authors": [a.get("name") for a in data.get("audit_author", [])],
    }


@mcp.tool()
async def get_chain_info(pdb_id: str) -> list[dict]:
    """List polymer chains for a PDB entry, each with its type, length, and one-letter sequence.

    Args:
        pdb_id: 4-character PDB ID, e.g. "1CRN", "6M0J".
    """
    pid = _normalize_pdb_id(pdb_id)
    async with httpx.AsyncClient(timeout=20.0) as client:
        r = await client.get(f"{PDB_API}/entry/{pid}")
        r.raise_for_status()
        entity_ids = (
            r.json()
            .get("rcsb_entry_container_identifiers", {})
            .get("polymer_entity_ids", [])
        )
        chains = []
        for eid in entity_ids:
            er = await client.get(f"{PDB_API}/polymer_entity/{pid}/{eid}")
            er.raise_for_status()
            poly = er.json().get("entity_poly", {})
            chains.append({
                "entity_id": eid,
                "type": poly.get("type"),
                "length": poly.get("rcsb_sample_sequence_length"),
                "sequence": poly.get("pdbx_seq_one_letter_code_can"),
            })
    return chains


@mcp.tool()
async def download_pdb_file(pdb_id: str) -> str:
    """Download the raw .pdb coordinate file as text. Rejects files larger than 5 MB.

    Args:
        pdb_id: 4-character PDB ID, e.g. "1CRN", "6M0J".
    """
    pid = _normalize_pdb_id(pdb_id)
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.get(f"{FILES_API}/{pid}.pdb")
        r.raise_for_status()
        size = len(r.content)
        if size > MAX_PDB_BYTES:
            limit_mb = MAX_PDB_BYTES // (1024 * 1024)
            raise ValueError(
                f"{pid}.pdb is {size / 1e6:.1f} MB, exceeds the {limit_mb} MB tool limit. "
                "Large assemblies (ribosomes, virus capsids) should be fetched directly "
                "from https://files.rcsb.org/ in mmCIF format."
            )
    return r.text


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
