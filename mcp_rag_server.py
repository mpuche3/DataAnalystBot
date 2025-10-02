# mcp_rag_server.py
import os, io, re, json, hashlib, time, glob
from typing import Any, Iterable, List, Dict, Tuple
from dataclasses import dataclass
from filelock import FileLock

# --- MCP low-level server (NOT fastMCP) ---
import asyncio
import mcp.server.stdio
import mcp.types as types
from mcp.server.lowlevel import Server, NotificationOptions
from mcp.server.models import InitializationOptions

# --- Vector store + embeddings ---
import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer

# --- Extractors ---
from pypdf import PdfReader
import docx2txt
from pptx import Presentation

# ---------- Configuration ----------
SERVER_NAME = "docs-rag"
KNOWLEDGE_DIR = os.environ.get("KNOWLEDGE_DIR", "./knowledge")  # set this!
INDEX_DIR = os.environ.get("RAG_DB_DIR", os.path.join(".rag_index"))
PERSIST_PATH = os.path.join(INDEX_DIR, "chroma")
MANIFEST_PATH = os.path.join(INDEX_DIR, "manifest.json")
LOCK_PATH = os.path.join(INDEX_DIR, ".lock")
EMBED_MODEL = os.environ.get("EMBEDDINGS_MODEL", "all-MiniLM-L6-v2")
CHUNK_WORDS = int(os.environ.get("CHUNK_WORDS", "800"))
CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "120"))

os.makedirs(INDEX_DIR, exist_ok=True)

# ---------- Helpers ----------
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def words(text: str) -> List[str]:
    return re.findall(r"\S+", text)

def chunk_text(text: str, chunk_words: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP) -> List[str]:
    toks = words(text)
    out = []
    i = 0
    while i < len(toks):
        j = min(i + chunk_words, len(toks))
        out.append(" ".join(toks[i:j]))
        if j == len(toks): break
        i = max(j - overlap, i + 1)
    return out

def ext_of(path: str) -> str:
    return os.path.splitext(path)[1].lower()

def read_text_from_file(path: str) -> str:
    e = ext_of(path)
    if e in [".txt", ".md", ".csv", ".log"]:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    if e == ".pdf":
        text_parts = []
        with open(path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                t = page.extract_text() or ""
                if t.strip(): text_parts.append(t)
        return "\n\n".join(text_parts)
    if e in [".docx"]:
        return docx2txt.process(path) or ""
    if e in [".pptx", ".ppsx"]:
        prs = Presentation(path)
        slides = []
        for s in prs.slides:
            slide_text = []
            for shape in s.shapes:
                if hasattr(shape, "text"):
                    slide_text.append(shape.text)
            if slide_text:
                slides.append("\n".join(slide_text))
        return "\n\n---\n\n".join(slides)
    # unsupported -> skip
    return ""

def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S")

def load_manifest() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(MANIFEST_PATH): return {}
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        try: return json.load(f)
        except Exception: return {}

def save_manifest(manifest: Dict[str, Dict[str, Any]]):
    tmp = MANIFEST_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    os.replace(tmp, MANIFEST_PATH)

# ---------- Embeddings + Chroma ----------
@dataclass
class Index:
    client: chromadb.Client
    collection: chromadb.Collection
    embedder: SentenceTransformer

def build_index() -> Index:
    client = chromadb.PersistentClient(path=PERSIST_PATH)
    coll = client.get_or_create_collection(name="docs", metadata={"hnsw:space": "cosine"})
    embedder = SentenceTransformer(EMBED_MODEL)
    return Index(client, coll, embedder)

INDEX = build_index()

def embed(texts: List[str]) -> List[List[float]]:
    return INDEX.embedder.encode(texts, normalize_embeddings=True).tolist()

# ---------- Scanning & Incremental Sync ----------
SUPPORTED_EXTS = {".pdf", ".docx", ".pptx", ".ppsx", ".txt", ".md", ".csv", ".log"}

def iter_files(base: str, path_glob: str | None = None) -> Iterable[str]:
    if path_glob:
        for p in glob.glob(os.path.join(base, path_glob), recursive=True):
            if os.path.isfile(p) and ext_of(p) in SUPPORTED_EXTS: yield p
        return
    for root, _, files in os.walk(base):
        for fn in files:
            p = os.path.join(root, fn)
            if ext_of(p) in SUPPORTED_EXTS:
                yield p

def index_one_file(path: str, manifest: Dict[str, Dict[str, Any]]) -> Tuple[int, int]:
    """Return (#added, #deleted-before-add) for this file (delete-then-insert if changed)."""
    text = read_text_from_file(path)
    if not text.strip():
        # If previously indexed, remove it
        if path in manifest:
            INDEX.collection.delete(where={"path": path})
            manifest.pop(path, None)
            return (0, 1)
        return (0, 0)

    new_sha = sha256_file(path)
    old_sha = manifest.get(path, {}).get("sha256")
    # If unchanged, do nothing
    if new_sha == old_sha:
        return (0, 0)

    # delete previous chunks (if any)
    if old_sha:
        INDEX.collection.delete(where={"path": path})

    chunks = chunk_text(text)
    if not chunks:
        if path in manifest:
            INDEX.collection.delete(where={"path": path})
            manifest.pop(path, None)
            return (0, 1)
        return (0, 0)

    ids = [f"{path}:::{i}" for i in range(len(chunks))]
    metadatas = [{"path": path, "sha256": new_sha, "chunk_index": i, "ext": ext_of(path)} for i in range(len(chunks))]
    embeddings = embed(chunks)
    INDEX.collection.add(documents=chunks, ids=ids, embeddings=embeddings, metadatas=metadatas)

    manifest[path] = {
        "sha256": new_sha,
        "ext": ext_of(path),
        "chunks": len(chunks),
        "mtime": os.path.getmtime(path),
        "last_indexed": now_iso(),
    }
    return (len(chunks), 1 if old_sha else 0)

def sync_index(path_glob: str | None = None) -> Dict[str, Any]:
    os.makedirs(INDEX_DIR, exist_ok=True)
    lock = FileLock(LOCK_PATH)
    with lock:
        manifest = load_manifest()
        seen = set()
        added_chunks = 0
        deleted_docs = 0

        # add/update
        for p in iter_files(KNOWLEDGE_DIR, path_glob):
            seen.add(p)
            a, d = index_one_file(p, manifest)
            added_chunks += a
            deleted_docs += d

        # deletions: anything in manifest that no longer exists or filtered by glob
        to_delete = []
        for p in list(manifest.keys()):
            if path_glob and not glob.fnmatch.fnmatch(os.path.relpath(p, KNOWLEDGE_DIR), path_glob):
                continue  # keep; out-of-scope this run
            if not os.path.exists(p):
                to_delete.append(p)

        for p in to_delete:
            INDEX.collection.delete(where={"path": p})
            manifest.pop(p, None)
            deleted_docs += 1

        save_manifest(manifest)

        return {
            "indexed_files": len([p for p in seen if p in manifest]),
            "added_chunks": added_chunks,
            "deleted_docs": deleted_docs,
            "manifest_count": len(manifest),
        }

def search(query: str, top_k: int = 8, path_glob: str | None = None, exts: List[str] | None = None):
    where = {}
    if path_glob:
        # store relative for matching; Chroma doesn't support glob natively. We'll filter post-query.
        pass
    if exts:
        where = {"ext": {"$in": [e.lower() for e in exts]}}
    res = INDEX.collection.query(
        query_texts=[query],
        n_results=max(1, min(50, top_k)),
        where=where or None,
        include=["metadatas", "documents", "distances"],
    )
    results = []
    if not res["ids"]:
        return results
    ids = res["ids"][0]
    docs = res["documents"][0]
    metas = res["metadatas"][0]
    dists = res["distances"][0]
    for id_, doc, meta, dist in zip(ids, docs, metas, dists):
        path = meta.get("path", "")
        if path_glob:
            rel = os.path.relpath(path, KNOWLEDGE_DIR)
            if not glob.fnmatch.fnmatch(rel, path_glob):  # filter
                continue
        results.append({
            "path": path,
            "score": float(1.0 - dist) if dist is not None else None,  # cosine → similarity
            "sha256": meta.get("sha256"),
            "chunk_index": meta.get("chunk_index"),
            "ext": meta.get("ext"),
            "snippet": doc[:800]
        })
    return results[:top_k]

def list_docs():
    manifest = load_manifest()
    rows = []
    for p, info in manifest.items():
        rows.append({
            "path": p,
            "ext": info.get("ext"),
            "sha256": info.get("sha256"),
            "chunks": info.get("chunks"),
            "last_indexed": info.get("last_indexed"),
        })
    rows.sort(key=lambda r: r["path"].lower())
    return rows

def read_file(path: str, max_chars: int = 2000) -> str:
    if not os.path.isfile(path):
        return ""
    text = read_text_from_file(path)
    return text[:max_chars]

def delete_doc(path: str) -> bool:
    manifest = load_manifest()
    if path in manifest:
        INDEX.collection.delete(where={"path": path})
        manifest.pop(path, None)
        save_manifest(manifest)
        return True
    return False

# ---------- MCP server (low-level) ----------
server = Server(SERVER_NAME)

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="docs.sync_index",
            description="Incrementally index the KNOWLEDGE_DIR (add/update/remove). Optional path_glob narrows scope.",
            inputSchema={
                "type": "object",
                "properties": {
                    "path_glob": {"type": "string", "description": "Optional glob relative to KNOWLEDGE_DIR"}
                }
            },
            outputSchema={"type": "object"}
        ),
        types.Tool(
            name="docs.search",
            description="Semantic search over indexed chunks. Returns snippets with file paths.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 8},
                    "path_glob": {"type": "string"},
                    "exts": {"type": "array", "items": {"type": "string"}}
                },
                "required": ["query"]
            },
            outputSchema={"type": "object"}
        ),
        types.Tool(
            name="docs.list_docs",
            description="List indexed files.",
            inputSchema={"type": "object"}
        ),
        types.Tool(
            name="docs.read",
            description="Read original text from a file (first N chars).",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "max_chars": {"type": "integer", "default": 2000}
                },
                "required": ["path"]
            }
        ),
        types.Tool(
            name="docs.delete_doc",
            description="Remove a file and its vectors from the index.",
            inputSchema={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"]
            }
        ),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any]) -> Any:
    if name == "docs.sync_index":
        res = sync_index(arguments.get("path_glob"))
        return {"ok": True, **res}

    if name == "docs.search":
        query = arguments["query"]
        top_k = int(arguments.get("top_k", 8))
        path_glob = arguments.get("path_glob")
        exts = arguments.get("exts")
        hits = search(query, top_k=top_k, path_glob=path_glob, exts=exts)
        return {
            "results": hits,
            "note": "Each result contains path/snippet/score. Use docs.read to open the file if needed."
        }

    if name == "docs.list_docs":
        return {"docs": list_docs()}

    if name == "docs.read":
        path = arguments["path"]
        max_chars = int(arguments.get("max_chars", 2000))
        return {"path": path, "content": read_file(path, max_chars=max_chars)}

    if name == "docs.delete_doc":
        path = arguments["path"]
        ok = delete_doc(path)
        return {"deleted": ok}

    raise ValueError(f"Unknown tool {name}")

async def run():
    async with mcp.server.stdio.stdio_server() as (read, write):
        await server.run(
            read, write,
            InitializationOptions(
                server_name=SERVER_NAME,
                server_version="0.1.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={}
                )
            )
        )

if __name__ == "__main__":
    asyncio.run(run())
