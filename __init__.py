import os
import json

# Safely attempt to import pypdf, with a fallback flag
try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

def search_knowledge_base(args: dict, **kwargs) -> str:
    """
    Search local textbooks, PDFs, markdown notes, and reference docs for specific information.
    
    Args:
        query (str): The search terms or question to look up.
    """
    try:
        query = args.get("query", "").lower()
        if not query:
            return json.dumps({"error": "Query string cannot be empty."})
        
        docs_dir = os.path.expanduser("~/.hermes/knowledge_docs")
        if not os.path.exists(docs_dir):
            return json.dumps({"results": [], "message": "Knowledge directory does not exist."})
        
        results = []
        
        for filename in os.listdir(docs_dir):
            filepath = os.path.join(docs_dir, filename)
            
            # Handle Text & Markdown files
            if filename.endswith((".txt", ".md", ".json", ".csv", ".py", ".yaml")):
                try:
                    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                        if query in content.lower():
                            results.append({
                                "source": filename,
                                "snippet": content[:1000]
                            })
                except Exception:
                    continue
                    
            # Handle PDF Textbooks (only if pypdf is available)
            elif filename.endswith(".pdf") and HAS_PYPDF:
                try:
                    reader = PdfReader(filepath)
                    for page_num, page in enumerate(reader.pages):
                        text = page.extract_text()
                        if text and query in text.lower():
                            results.append({
                                "source": f"{filename} (Page {page_num + 1})",
                                "snippet": text[:1000]
                            })
                            break 
                except Exception:
                    continue
                        
        return json.dumps({"query": query, "matches": results[:3]})
    
    except Exception as e:
        return json.dumps({"error": str(e)})

def register(ctx):
    schema = {
        "name": "search_knowledge_base",
        "description": "Search local textbooks, PDFs, code, and reference docs for answers.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keywords or question to search the textbook knowledge base for."
                }
            },
            "required": ["query"]
        }
    }
    
    ctx.register_tool(
        name="search_knowledge_base",
        toolset="hermes-local-rag",
        schema=schema,
        handler=search_knowledge_base
    )
