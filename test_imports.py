#!/usr/bin/env python3
"""Test script to verify all required modules for mcp_rag_server.py are installed."""

import sys

def test_imports():
    try:
        import filelock
        print(f"✓ filelock: {filelock.__version__}")
    except ImportError as e:
        print(f"✗ filelock: {e}")
        return False
    
    try:
        import mcp
        version = getattr(mcp, '__version__', '(version not available)')
        print(f"✓ mcp: {version}")
    except ImportError as e:
        print(f"✗ mcp: {e}")
        return False
    
    try:
        import chromadb
        print(f"✓ chromadb: {chromadb.__version__}")
    except ImportError as e:
        print(f"✗ chromadb: {e}")
        return False
    
    try:
        import sentence_transformers
        print(f"✓ sentence-transformers: {sentence_transformers.__version__}")
    except ImportError as e:
        print(f"✗ sentence-transformers: {e}")
        return False
    
    try:
        import pypdf
        print(f"✓ pypdf: {pypdf.__version__}")
    except ImportError as e:
        print(f"✗ pypdf: {e}")
        return False
    
    try:
        import docx2txt
        print(f"✓ docx2txt: (version not available)")
    except ImportError as e:
        print(f"✗ docx2txt: {e}")
        return False
    
    try:
        import pptx
        print(f"✓ python-pptx: {pptx.__version__}")
    except ImportError as e:
        print(f"✗ python-pptx: {e}")
        return False
    
    print("\n✓ All required modules are successfully installed!")
    return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
