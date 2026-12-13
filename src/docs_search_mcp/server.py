from mcp.server.mcpserver import MCPServer

from docs_search_mcp import search
from docs_search_mcp.indexer import index_folder as run_index

mcp = MCPServer("docs-search")


@mcp.tool()
def ping() -> str:
    """Check that the server is running."""
    return "pong"


@mcp.tool()
def index_folder(folder: str) -> dict:
    """Index all files in a folder (including subfolders) so they can be
    searched by meaning. Use this when the user asks to index, scan or
    prepare a folder, or after new files were added to it. Only new or
    changed files are processed, so running it again is fast.
    Returns a summary: new, updated, unchanged and removed files."""
    return run_index(folder)


@mcp.tool()
def search_files(query: str, file_type: str | None = None,
                 folder: str | None = None, top_k: int = 5) -> dict:
    """Search the user's indexed files by meaning (works in Hebrew and English).
    Use this when the user asks to find a file, lecture, document, song,
    or information inside their files.
    file_type (optional): document, presentation, spreadsheet, audio, video,
    image, archive or other.
    folder (optional): search only in this indexed folder.
    Returns the most relevant passages with file name, path and score."""
    return search.search_files(query, file_type, folder, top_k)


@mcp.tool()
def get_file_info(path: str) -> dict:
    """Get details and the text content of one indexed file.
    Use this after search_files, when you need to read more of a file
    than the short passage in the search results.
    Only files that are in the index can be read."""
    return search.get_file_info(path)


if __name__ == "__main__":
    mcp.run()