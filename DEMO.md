# 🎓 Mini GDrive - Instructor Demo Guide

Use this guide to walk your instructor through exactly how the Mini GDrive implements the core principles of Distributed Computing.

---

## 🛠️ Prep Step: Start the System
Before the demo starts, ensure the system is running:
1. Double-click **`start-all.bat`** to boot the Next.js client, the Metadata server, and the 3 Storage nodes.
2. Open `http://localhost:3000` in your browser.

---

## 1. Naming Service
**The Principle:** Mapping human-friendly names (like `presentation.pdf`) to internal IDs and physical machine locations so the user doesn't need to know *where* the data lives.

**How to Demo to Instructor:**
1. **Action:** Open `http://localhost:3000` and upload a file named `my_assignment.png`.
2. **Explain:** "Notice how the UI only shows `my_assignment.png`. As a user, I have no idea which of the 3 storage nodes holds this file."
3. **Show Code/DB:** Open your terminal for the Metadata Server. Show the SQLite database or the system logs indicating that `my_assignment.png` was mapped to a unique UUID (e.g. `a72766...`) and assigned to specifically `http://localhost:5001` and `http://localhost:5003`. 
4. **Summary:** The Metadata Server translates the human name into physical locations.

---

## 2. Replication
**The Principle:** Storing multiple copies of the data across different isolated nodes to ensure fault tolerance and high availability.

**How to Demo to Instructor:**
1. **Action:** Look at the UI for the file you just uploaded. The "Stored Files" section will display which explicit nodes the file is partitioned to (e.g., `Node 1, Node 3`).
2. **Prove it:** Open your visual file explorer or terminal and navigate to `storage-node/storage-data-5001`, `storage-node/storage-data-5002`, and `storage-node/storage-data-5003`.
3. **Show the files:** Show the instructor that precisely TWO of these directories contain the newly uploaded data, while the third remains empty.
4. **The Failover Test (Optional but highly recommended):** 
   - Kill the terminal window running `Storage Node 1`.
   - Go to the UI and click **Download** on the file.
   - Explain: "Even though Node 1 crashed, the Metadata Server's `GET /download` automatically fell back to the replica node to serve the file seamlessly."

---

## 3. Remote Procedure Calls (RPC)
**The Principle:** Hiding the complexity of network calls so that programs can execute procedures on other machines as if they were local functions.

**How to Demo to Instructor:**
1. **Action:** Show the Next.js Frontend codebase (`client/src/app/page.js`).
2. **Explain:** Reiterate that the Frontend never talks to the storage nodes. It makes a blind HTTP request to the Gateway API.
3. **Show the Metadata Server Log:** Upload another file, and switch to the Metadata Server terminal.
4. **Explain the logs:** Point out how the Metadata Server receives the upload, then initiates HTTP `POST /store` requests to the Storage Nodes. It treats the remote machines' APIs exactly like local procedure execution, waiting for them to return `200 OK` before notifying the client it succeeded.

---

## 4. Synchronization (Concurrency Control)
**The Principle:** Managing simultaneous requests to prevent race conditions from corrupting the distributed state.

**How to Demo to Instructor:**
1. **Action:** Open `metadata-server/main.py`.
2. **Show the Code:** Scroll to the `get_file_lock()` function and the `async with lock:` block in the `upload_file` and `delete_file` methods.
3. **Explain:** Tell the instructor: "We use an asynchronous, in-memory Lock dictionary. In a real distributed system, if two clients tried to delete and rewrite the exact same file at the exact same millisecond, half our storage replicas might end up dropping the file while the other half process the new write. By enforcing an `async with lock:` on the specific `file_id`, we force these distributed storage RPCs to queue synchronously for the same file, keeping all nodes perfectly consistent."
