"""
Metadata Server - FastAPI
=========================
Core coordinator of the Mini Google Drive distributed system.

Distributed Computing Concepts Implemented:
- RPC (Remote Procedure Call): HTTP-based communication between services.
  The metadata server calls storage node APIs to store/retrieve/delete files.
- Replication: Each file is stored on 2 out of 3 storage nodes for redundancy.
  If one node fails, the file can still be retrieved from the replica.
- Synchronization: In-memory async locks prevent concurrent writes to the
  same file, ensuring data consistency in the distributed system.
- Naming Service: Maps user-friendly file names to internal file IDs and
  their storage locations (which nodes hold the file).
"""

import uuid
import json
import random
import asyncio
import logging
from datetime import datetime
import mimetypes
from contextlib import asynccontextmanager

import httpx
import aiosqlite
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

# --- Configuration ---
PORT = 5000
STORAGE_NODES = [
    "http://localhost:5001",
    "http://localhost:5002",
    "http://localhost:5003",
]
REPLICATION_FACTOR = 2  # Store each file on 2 nodes
DB_PATH = "metadata.db"

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="[metadata-server] %(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("metadata-server")

# --- Synchronization ---
# In-memory lock dictionary for preventing simultaneous writes to the same file.
# This simulates distributed locking in a real system.
file_locks: dict[str, asyncio.Lock] = {}


def get_file_lock(file_id: str) -> asyncio.Lock:
    """
    Synchronization: Get or create a lock for a specific file.
    Prevents concurrent operations on the same file across the distributed system.
    """
    if file_id not in file_locks:
        file_locks[file_id] = asyncio.Lock()
    return file_locks[file_id]


# --- Database Setup ---
async def init_db():
    """Initialize SQLite database with the files metadata table."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS files (
                id TEXT PRIMARY KEY,
                file_name TEXT NOT NULL,
                storage_nodes TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        await db.commit()
    logger.info("Database initialized")


# --- Lifespan ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: initialize DB on startup."""
    await init_db()
    yield


# --- FastAPI App ---
app = FastAPI(title="Metadata Server", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def check_node_health(node_url: str) -> bool:
    """Check if a storage node is available."""
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get(f"{node_url}/health")
            return resp.status_code == 200
    except Exception:
        return False


async def get_available_nodes() -> list[str]:
    """Get list of currently available storage nodes."""
    available = []
    for node in STORAGE_NODES:
        if await check_node_health(node):
            available.append(node)
    return available


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file to the distributed storage system.

    Flow:
    1. Generate unique file ID (naming service)
    2. Select 2 random storage nodes (replication strategy)
    3. Send file to both selected nodes via HTTP (RPC)
    4. Store metadata in SQLite (naming service mapping)

    Synchronization: Acquires a lock for the file ID to prevent
    concurrent writes to the same file.
    """
    file_id = str(uuid.uuid4())
    file_name = file.filename or "unnamed"
    lock = get_file_lock(file_id)

    async with lock:
        logger.info(f"Upload started: '{file_name}' → ID: {file_id}")

        # Read file contents once for replication to multiple nodes
        file_contents = await file.read()

        # Replication: Select REPLICATION_FACTOR nodes randomly
        available_nodes = await get_available_nodes()
        if len(available_nodes) < REPLICATION_FACTOR:
            logger.error(f"Not enough storage nodes available. Need {REPLICATION_FACTOR}, got {len(available_nodes)}")
            raise HTTPException(
                status_code=503,
                detail=f"Not enough storage nodes available (need {REPLICATION_FACTOR}, have {len(available_nodes)})",
            )

        selected_nodes = random.sample(available_nodes, REPLICATION_FACTOR)
        successful_nodes = []

        # RPC: Send file to each selected storage node
        for node_url in selected_nodes:
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(
                        f"{node_url}/store",
                        params={"file_id": file_id},
                        files={"file": (file_name, file_contents, "application/octet-stream")},
                    )
                    if resp.status_code == 200:
                        successful_nodes.append(node_url)
                        logger.info(f"Replicated '{file_id}' to {node_url}")
                    else:
                        logger.warning(f"Failed to replicate to {node_url}: {resp.text}")
            except Exception as e:
                logger.warning(f"Failed to reach {node_url}: {e}")

        if not successful_nodes:
            raise HTTPException(status_code=500, detail="Failed to store file on any node")

        # Naming Service: Store metadata mapping file_name → (id, storage_nodes)
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO files (id, file_name, storage_nodes, created_at) VALUES (?, ?, ?, ?)",
                (file_id, file_name, json.dumps(successful_nodes), datetime.utcnow().isoformat()),
            )
            await db.commit()

        logger.info(f"Upload complete: '{file_name}' stored on {successful_nodes}")
        return {
            "status": "ok",
            "file_id": file_id,
            "file_name": file_name,
            "storage_nodes": successful_nodes,
            "replicas": len(successful_nodes),
        }


@app.get("/files")
async def list_files():
    """
    Naming Service: Return all file metadata.
    Maps user-facing file names to their internal IDs and storage locations.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM files ORDER BY created_at DESC")
        rows = await cursor.fetchall()

    files = []
    for row in rows:
        files.append({
            "id": row["id"],
            "file_name": row["file_name"],
            "storage_nodes": json.loads(row["storage_nodes"]),
            "created_at": row["created_at"],
        })

    logger.info(f"Listed {len(files)} files")
    return {"files": files}


@app.get("/download/{file_id}")
async def download_file(file_id: str):
    """
    Download a file from the distributed storage.

    Flow:
    1. Look up metadata (naming service: id → storage nodes)
    2. Try each storage node until one responds (replication failover)
    3. Stream file back to the client

    Replication benefit: If one node is down, the file is still
    available from the replica node.
    """
    # Naming Service: Resolve file_id to storage nodes
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM files WHERE id = ?", (file_id,))
        row = await cursor.fetchone()

    if not row:
        raise HTTPException(status_code=404, detail="File not found")

    file_name = row["file_name"]
    storage_nodes = json.loads(row["storage_nodes"])
    
    mime_type, _ = mimetypes.guess_type(file_name)
    mime_type = mime_type or "application/octet-stream"

    # Replication Failover: Try each replica node until one succeeds
    for node_url in storage_nodes:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.get(f"{node_url}/file/{file_id}")
                if resp.status_code == 200:
                    logger.info(f"Downloading '{file_name}' from {node_url}")
                    return StreamingResponse(
                        iter([resp.content]),
                        media_type=mime_type,
                        headers={"Content-Disposition": f'attachment; filename="{file_name}"'},
                    )
        except Exception as e:
            logger.warning(f"Node {node_url} unavailable for download: {e}")

    raise HTTPException(status_code=503, detail="File unavailable from all storage nodes")


@app.delete("/file/{file_id}")
async def delete_file(file_id: str):
    """
    Delete a file from the distributed storage.

    Flow:
    1. Look up metadata (naming service)
    2. Delete from ALL storage nodes (consistency)
    3. Remove metadata from database

    Synchronization: Acquires lock to prevent concurrent delete/download races.
    """
    lock = get_file_lock(file_id)

    async with lock:
        # Naming Service: Resolve file_id to storage nodes
        async with aiosqlite.connect(DB_PATH) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM files WHERE id = ?", (file_id,))
            row = await cursor.fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="File not found")

        storage_nodes = json.loads(row["storage_nodes"])

        # RPC: Delete from all replica nodes
        for node_url in storage_nodes:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.delete(f"{node_url}/file/{file_id}")
                    if resp.status_code == 200:
                        logger.info(f"Deleted '{file_id}' from {node_url}")
                    else:
                        logger.warning(f"Failed to delete from {node_url}: {resp.text}")
            except Exception as e:
                logger.warning(f"Failed to reach {node_url} for deletion: {e}")

        # Remove metadata
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("DELETE FROM files WHERE id = ?", (file_id,))
            await db.commit()

        # Clean up lock
        if file_id in file_locks:
            del file_locks[file_id]

        logger.info(f"File '{file_id}' fully deleted")
        return {"status": "ok", "file_id": file_id}


if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting metadata server on port {PORT}")
    uvicorn.run(app, host="127.0.0.1", port=PORT)
