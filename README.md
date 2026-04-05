# Mini Google Drive - Distributed File System

A full-stack distributed system simulating a cloud file storage environment. Built with Next.js (Frontend & Gateway API), a central FastAPI Metadata Server, and three independent FastAPI Storage Nodes.

---

## 🚀 How to Run the Project

### Prerequisites

- Python 3.9+
- Node.js 18+

### The Easiest Way (Windows)

Double-click the **`start-all.bat`** file in the root directory. It will automatically open 5 terminal windows and start all components. The frontend will be available at `http://localhost:3000`.

### Manual Startup (Terminal/Command Prompt)

Open 5 separate terminal tabs and run the following in order:

**1. Start Storage Node 1 (Port 5001)**

```bash
cd storage-node
pip install -r requirements.txt
python main.py 5001
```

**2. Start Storage Node 2 (Port 5002)**

```bash
cd storage-node
python main.py 5002
```

**3. Start Storage Node 3 (Port 5003)**

```bash
cd storage-node
python main.py 5003
```

**4. Start Metadata Server (Port 5000)**

```bash
cd metadata-server
pip install -r requirements.txt
python main.py
```

**5. Start Next.js Client (Port 3000)**

```bash
cd client
npm install
npm run dev
```

Go to `http://localhost:3000` to interact with the UI.

---

## 🧠 Distributed Computing Principles Applied

This project was built explicitly to demonstrate four core Distributed Computing (DC) concepts. Here is how and where they are implemented:

### 1. Remote Procedure Call (RPC)

**Concept:** Allowing a program to execute a subroutine or procedure in another address space (commonly on another computer on a shared network), without the programmer explicitly coding the details for this remote interaction.
**Where it's applied in the codebase:**

- **Frontend Gateway → Metadata Server:** The Next.js API Routes (e.g., `client/src/app/api/upload/route.js`) act as an RPC proxy. When the client uploads a file, it calls the Next.js backend, which seamlessly executes a remote call to the FastAPI Metadata server using standard `fetch()`.
- **Metadata Server → Storage Nodes:** Inside `metadata-server/main.py`, the Metadata Server uses Python's `httpx` async library to perform HTTP RPCs to the storage nodes (`POST /store`, `DELETE /file/{id}`). The metadata server treats file storage as a remote function call to independent node services.

### 2. Replication

**Concept:** Storing copies of data on multiple independent nodes to ensure high availability and fault tolerance (if one node crashes, data isn't lost).
**Where it's applied in the codebase:**

- **Dynamic Allocation:** In `metadata-server/main.py`, the system has a `REPLICATION_FACTOR = 2`. When a user attempts to upload a file, the server checks the network for healthy storage nodes, randomly selects 2 of them, and sends the file to both.
- **Failover on Download:** In the `/download/{file_id}` endpoint, the server loops through the known replica nodes. If the first node holding the file is down, it smoothly falls back to the second node, keeping the system resilient to individual node failure.

### 3. Synchronization (Concurrency Control)

**Concept:** Managing the sequence of operations from multiple competing processes to prevent conflicts, race conditions, or data corruption when mutating shared state.
**Where it's applied in the codebase:**

- **In-Memory File Locking:** Inside `metadata-server/main.py`, the system relies on an `asyncio.Lock` dictionary keyed by the `file_id`.
- **Preventing Race Conditions:** If two users (or two automated tasks) hit the system at the exact same millisecond trying to delete or overwrite the exact same file, the lock ensures that the distributed RPCs to the storage nodes happen synchronously for that specific file. This guarantees that half the nodes don't prematurely delete a file while the other half are trying to read it.

### 4. Naming Service

**Concept:** A centralized or decentralized directory that maps human-readable identifiers to physical machine locations or internal system identifiers (similar to DNS).
**Where it's applied in the codebase:**

- **Location Transparency:** Users on the frontend only interact with their file via its original friendly name (e.g., `assignment.pdf`). They don't know, nor should they care, which exact port or IP address holds the file.
- **The SQLite Mapping:** Inside `metadata-server/main.py`, the `files` SQLite table acts as the active directory. It takes the `file_name` and maps it to a unique internal `id` (UUID), and furthermore maps that ID to a stringified JSON array of `storage_nodes` (`["http://localhost:5001", "http://localhost:5003"]`). When a user asks to download `assignment.pdf`, the system resolves the human name to the internal ID, retrieves the storage IPs, and serves the file.

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.js`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.

> > > > > > > 9146e578d2d0794991a7532a816b76075653dd9c
