import httpx
import pytest
import respx

from pdb_mcp import (
    MAX_PDB_BYTES,
    _normalize_pdb_id,
    download_pdb_file,
    get_chain_info,
    get_structure_summary,
)

ENTRY_URL = "https://data.rcsb.org/rest/v1/core/entry/1CRN"
ENTITY_URL = "https://data.rcsb.org/rest/v1/core/polymer_entity/1CRN/1"
FILE_URL = "https://files.rcsb.org/download/1CRN.pdb"


@respx.mock
async def test_get_structure_summary():
    respx.get(ENTRY_URL).mock(
        return_value=httpx.Response(200, json={
            "struct": {"title": "CRAMBIN"},
            "exptl": [{"method": "X-RAY DIFFRACTION"}],
            "rcsb_entry_info": {"resolution_combined": [1.5]},
            "rcsb_accession_info": {"deposit_date": "1981-04-30"},
            "audit_author": [{"name": "Hendrickson, W.A."}, {"name": "Teeter, M.M."}],
        })
    )
    result = await get_structure_summary("1crn")
    assert result == {
        "pdb_id": "1CRN",
        "title": "CRAMBIN",
        "method": "X-RAY DIFFRACTION",
        "resolution": [1.5],
        "deposited": "1981-04-30",
        "authors": ["Hendrickson, W.A.", "Teeter, M.M."],
    }


@respx.mock
async def test_get_chain_info():
    respx.get(ENTRY_URL).mock(
        return_value=httpx.Response(200, json={
            "rcsb_entry_container_identifiers": {"polymer_entity_ids": ["1"]},
        })
    )
    respx.get(ENTITY_URL).mock(
        return_value=httpx.Response(200, json={
            "entity_poly": {
                "type": "polypeptide(L)",
                "rcsb_sample_sequence_length": 46,
                "pdbx_seq_one_letter_code_can": "TTCCPSIVARSNFNVCRLPGTPEAICATYTGCIIIPGATCPGDYAN",
            },
        })
    )
    result = await get_chain_info("1CRN")
    assert result == [{
        "entity_id": "1",
        "type": "polypeptide(L)",
        "length": 46,
        "sequence": "TTCCPSIVARSNFNVCRLPGTPEAICATYTGCIIIPGATCPGDYAN",
    }]


@respx.mock
async def test_download_pdb_file():
    respx.get(FILE_URL).mock(return_value=httpx.Response(200, text="HEADER ..."))
    result = await download_pdb_file("1crn")
    assert result.startswith("HEADER")


@respx.mock
async def test_download_pdb_file_rejects_oversize():
    oversize = "A" * (MAX_PDB_BYTES + 1)
    respx.get(FILE_URL).mock(return_value=httpx.Response(200, text=oversize))
    with pytest.raises(ValueError, match="exceeds"):
        await download_pdb_file("1CRN")


@pytest.mark.parametrize("bad", ["", "12", "TOOLONG", "1C@N", "   "])
def test_normalize_pdb_id_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        _normalize_pdb_id(bad)


def test_normalize_pdb_id_uppercases_and_trims():
    assert _normalize_pdb_id("  6m0j  ") == "6M0J"


@respx.mock
async def test_missing_entry_raises():
    respx.get(ENTRY_URL).mock(return_value=httpx.Response(404))
    with pytest.raises(httpx.HTTPStatusError):
        await get_structure_summary("1CRN")
