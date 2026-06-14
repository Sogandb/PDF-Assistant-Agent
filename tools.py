import fitz  # PyMuPDF


def search_pdf_text(query: str, pdf_text: str) -> str:
    """
    Search for specific information within the PDF text content.
    Returns relevant sections that match the query.
    """
    lines = pdf_text.split('\n')
    relevant_lines = []
    query_lower = query.lower()

    for i, line in enumerate(lines):
        if query_lower in line.lower():
            start = max(0, i - 2)
            end = min(len(lines), i + 3)
            context = '\n'.join(lines[start:end])
            relevant_lines.append(context)

    if relevant_lines:
        return '\n---\n'.join(relevant_lines[:5])
    return f"No results found for query: {query}"


def get_pdf_metadata(pdf_path: str) -> str:
    """
    Extract metadata from a PDF file including title, author, page count.
    """
    try:
        doc = fitz.open(pdf_path)
        metadata = doc.metadata
        page_count = len(doc)
        doc.close()

        return f"""
PDF Metadata:
- Title: {metadata.get('title', 'Unknown')}
- Author: {metadata.get('author', 'Unknown')}
- Subject: {metadata.get('subject', 'Unknown')}
- Total Pages: {page_count}
- Creator: {metadata.get('creator', 'Unknown')}
        """.strip()
    except Exception as e:
        return f"Could not extract metadata: {e}"


def get_page_content(page_number: int, pdf_text: str) -> str:
    """
    Get the text content of a specific page from the PDF.
    """
    pages = pdf_text.split('--- Page ')

    if page_number < 1 or page_number >= len(pages):
        return f"Page {page_number} not found. Document has {len(pages)-1} pages."

    return f"--- Page {pages[page_number]}"


def handle_tool_call(tool_name: str, tool_args: dict, pdf_text: str, pdf_path: str) -> str:
    """
    Execute a tool call and return the result.
    """
    if tool_name == "search_pdf_text":
        return search_pdf_text(tool_args["query"], pdf_text)
    elif tool_name == "get_pdf_metadata":
        return get_pdf_metadata(pdf_path)
    elif tool_name == "get_page_content":
        return get_page_content(tool_args["page_number"], pdf_text)
    else:
        return f"Unknown tool: {tool_name}"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_pdf_text",
            "description": "Search for specific information within the PDF text content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query to look for in the PDF"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_page_content",
            "description": "Get the text content of a specific page number from the PDF.",
            "parameters": {
                "type": "object",
                "properties": {
                    "page_number": {
                        "type": "integer",
                        "description": "The page number to retrieve (1-indexed)"
                    }
                },
                "required": ["page_number"]
            }
        }
    }
]


