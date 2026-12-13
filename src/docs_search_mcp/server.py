from collections import Counter

from mcp.server.fastmcp import FastMCP

from docs_search_mcp.scanner import scan_folder

mcp = FastMCP("docs-search")


@mcp.tool()
def ping() -> str:
    """Check that the server is running."""
    return "pong"


@mcp.tool()
def index_folder(folder: str) -> dict:
    """Scan a folder (including subfolders) and index its files.
    Use this when the user wants to organize, index or prepare a folder
    for searching. Returns how many files of each type were found."""
    records = scan_folder(folder)
    counts = Counter(r.file_type for r in records)
    return {
        "folder": folder,
        "total_files": len(records),
        "by_type": dict(counts),
    }


if __name__ == "__main__":
    mcp.run()