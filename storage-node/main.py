"""
Storage Node - FastAPI Server
=============================
Part of Mini Google Drive Distributed System.

Each storage node is an independent server that stores files locally.
Multiple instances run on different ports (5001, 5002, 5003) to simulate
distributed storage across different machines.

Distributed Computing Concepts:
- RPC: HTTP endpoints act as remote procedure calls for file operations
- Replication: The metadata server replicates files to multiple storage nodes
"""

import os
import sys
import logging
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

# --- Configuration ---
# Each storage node stores files in its own directory based on the port
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5001
NODE_ID = f"node-{PORT}"
STORAGE_DIR = Path(f"./storage-data-{PORT}")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format=f"[{NODE_ID}] %(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(NODE_ID)

# --- FastAPI App ---
app = FastAPI(title=f"Storage Node ({NODE_ID})", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint for the metadata server to verify node availability."""
    return {"status": "ok", "node_id": NODE_ID, "port": PORT}


@app.post("/store")
async def store_file(file_id: str, file: UploadFile = File(...)):
    """
    Store a file on this node.

    RPC: This endpoint is called remotely by the Metadata Server
    during file upload. The metadata server selects which nodes
    receive the file (replication strategy).
    """
    file_path = STORAGE_DIR / file_id
    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)
        logger.info(f"Stored file '{file_id}' ({len(contents)} bytes)")
        return {"status": "ok", "file_id": file_id, "node_id": NODE_ID}
    except Exception as e:
        logger.error(f"Failed to store file '{file_id}': {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/file/{file_id}")
async def get_file(file_id: str):
    """
    Retrieve a file from this node.

    RPC: Called by the Metadata Server when a user requests a download.
    The metadata server resolves the file name to storage node locations
    (naming service) and fetches from an available replica.
    """
    file_path = STORAGE_DIR / file_id
    if not file_path.exists():
        logger.warning(f"File '{file_id}' not found")
        raise HTTPException(status_code=404, detail="File not found")
    logger.info(f"Serving file '{file_id}'")
    return FileResponse(path=str(file_path), filename=file_id)


@app.delete("/file/{file_id}")
async def delete_file(file_id: str):
    """
    Delete a file from this node.

    RPC: Called by the Metadata Server during file deletion.
    The server deletes from ALL replica nodes to maintain consistency.
    """
    file_path = STORAGE_DIR / file_id
    if not file_path.exists():
        logger.warning(f"File '{file_id}' not found for deletion")
        raise HTTPException(status_code=404, detail="File not found")
    os.remove(file_path)
    logger.info(f"Deleted file '{file_id}'")
    return {"status": "ok", "file_id": file_id, "node_id": NODE_ID}


if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting storage node on port {PORT}")
    uvicorn.run(app, host="127.0.0.1", port=PORT)
