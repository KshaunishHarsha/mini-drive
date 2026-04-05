# 🚀 Mini Google Drive using Distributed Computing Principles

You are a senior software engineer building a **Mini Google Drive using Distributed Computing principles**.

Generate a **complete full-stack distributed system** using:

- Next.js (frontend + API layer)
- FastAPI (Python backend)
- SQLite (metadata database)

The system must be modular, clean, and runnable locally.

---

# 🎯 PROJECT GOAL

Build a distributed file storage system with:

- Next.js frontend
- Next.js API routes (gateway layer)
- Metadata Server (FastAPI)
- Multiple Storage Nodes (FastAPI)
- SQLite database

---

# 🧱 TECH STACK

## Frontend + Gateway
- Next.js (App Router)
- Fetch API
- Tailwind (optional)

## Distributed Backend
- Python
- FastAPI
- Uvicorn
- SQLite (sqlite3)
- requests (or httpx for async calls)

---

# 🏗️ SYSTEM ARCHITECTURE

User → Next.js UI → Next.js API Routes → Metadata Server → Storage Nodes

Storage nodes run independently and simulate a distributed environment.

---

# 📁 PROJECT STRUCTURE
mini-google-drive/
client/ # Next.js app
metadata-server/ # FastAPI
storage-node-1/
storage-node-2/
storage-node-3/


Each component must run independently.

---

# 🧩 COMPONENT DETAILS

---

## 1. Next.js Frontend

Build UI with:

- File upload input
- File list view
- Download button
- Delete button

Keep UI simple and clean.

---

## 2. Next.js API Routes (Gateway Layer)

Acts as:

- RPC abstraction layer
- Proxy between frontend and backend

Create routes:

- POST /api/upload
- GET /api/files
- GET /api/download/[id]
- DELETE /api/file/[id]

Each route should forward requests to the Metadata Server.

---

## 3. Metadata Server (FastAPI)

This is the **core of the system**.

Responsibilities:

- Store metadata
- Select storage nodes
- Handle replication
- Implement synchronization
- Act as naming service

---

## 📦 DATABASE (SQLite)

Table: files

- id (primary key)
- file_name
- storage_nodes (JSON array)
- created_at

---

## 🔌 METADATA SERVER APIs

### POST /upload

- Accept file
- Select 2 storage nodes randomly
- Send file to both nodes (replication)
- Save metadata

---

### GET /files

- Return list of files

---

### GET /download/{id}

- Return available storage node URL

---

### DELETE /file/{id}

- Delete file from all nodes
- Remove metadata

---

## 🔐 SYNCHRONIZATION

- Implement in-memory locking
- Prevent simultaneous writes to same file
- Use dictionary or async lock

---

## 🔄 REPLICATION

- Store each file in 2 storage nodes
- If one fails, fallback to another

---

## 📛 NAMING SERVICE

- User interacts using file name
- Metadata server maps:

  file_name → storage_nodes

---

## 4. Storage Nodes (FastAPI)

Each storage node:

- Stores files locally
- Independent server

---

## 🔌 STORAGE NODE APIs

### POST /store

- Accept file
- Save to local directory

---

### GET /file/{id}

- Return file

---

### DELETE /file/{id}

- Delete file

---

## 🧪 DISTRIBUTION SIMULATION

Run services on:

- Next.js → 3000  
- Metadata Server → 5000  
- Storage Node 1 → 5001  
- Storage Node 2 → 5002  
- Storage Node 3 → 5003  

---

# 🔁 SYSTEM FLOWS

---

## Upload Flow

1. User uploads file via frontend  
2. Next.js API forwards request  
3. Metadata Server:
   - selects 2 storage nodes
   - sends file to both nodes
4. Metadata stored  

---

## Download Flow

1. User requests file  
2. Metadata server returns node  
3. File fetched  

---

## Delete Flow

1. Delete request  
2. Metadata server deletes from all nodes  
3. Metadata removed  

---

# ⚠️ ERROR HANDLING

- If one node fails → use replica
- Return meaningful errors

---

# 📦 OUTPUT REQUIREMENTS

Generate:

1. Next.js app (frontend + API routes)
2. FastAPI metadata server
3. FastAPI storage nodes (3 instances)
4. SQLite integration
5. Folder structure
6. Setup instructions
7. Run instructions

---

# 🧠 IMPORTANT

Code must:

- Be modular and readable
- Include comments explaining:
  - RPC (HTTP communication)
  - Replication
  - Synchronization
  - Naming service

---

# 🎯 BONUS (IF POSSIBLE)

- Use async FastAPI routes
- Use httpx instead of requests
- Add logging for debugging

---