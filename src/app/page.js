"use client";

import { useState, useEffect, useCallback } from "react";

export default function Home() {
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [uploadProgress, setUploadProgress] = useState("");
  const [error, setError] = useState("");

  // Fetch file list from the naming service via gateway
  const fetchFiles = useCallback(async () => {
    try {
      const res = await fetch("/api/files");
      const data = await res.json();
      if (data.files) {
        setFiles(data.files);
      }
      setError("");
    } catch (err) {
      setError("Cannot connect to server. Make sure all services are running.");
    }
  }, []);

  useEffect(() => {
    fetchFiles();
    const interval = setInterval(fetchFiles, 5000); // Auto-refresh every 5s
    return () => clearInterval(interval);
  }, [fetchFiles]);

  // Upload handler — sends file to gateway which forwards to metadata server
  const handleUpload = async (selectedFiles) => {
    if (!selectedFiles || selectedFiles.length === 0) return;

    setUploading(true);
    setError("");

    for (const file of selectedFiles) {
      try {
        setUploadProgress(`Uploading "${file.name}"...`);
        const formData = new FormData();
        formData.append("file", file);

        const res = await fetch("/api/upload", {
          method: "POST",
          body: formData,
        });

        const data = await res.json();
        if (!res.ok) {
          setError(data.detail || data.error || "Upload failed");
        }
      } catch (err) {
        setError(`Failed to upload "${file.name}"`);
      }
    }

    setUploadProgress("");
    setUploading(false);
    fetchFiles();
  };

  // Download handler — redirects to native endpoint so headers naturally resolve format
  const handleDownload = async (fileId, fileName) => {
    try {
      // Create a temporary link to the next.js API download endpoint.
      // This allows the browser to natively respect the Content-Disposition and Content-Type headers.
      const a = document.createElement("a");
      a.href = `/api/download/${fileId}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
    } catch (err) {
      setError("Download failed");
    }
  };

  // Delete handler — tells metadata server to remove from all replica nodes
  const handleDelete = async (fileId) => {
    if (!confirm("Delete this file from all storage nodes?")) return;
    try {
      const res = await fetch(`/api/file/${fileId}`, { method: "DELETE" });
      if (res.ok) {
        fetchFiles();
      } else {
        setError("Delete failed");
      }
    } catch (err) {
      setError("Delete failed");
    }
  };

  // Drag and drop handlers
  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleUpload(e.dataTransfer.files);
    }
  };

  const formatDate = (dateStr) => {
    const d = new Date(dateStr);
    return d.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getNodeLabel = (url) => {
    const port = url.split(":").pop();
    return `Node ${parseInt(port) - 5000}`;
  };

  return (
    <main className="container">
      {/* Header */}
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <div className="logo-icon">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
                <polyline points="3.27 6.96 12 12.01 20.73 6.96" />
                <line x1="12" y1="22.08" x2="12" y2="12" />
              </svg>
            </div>
            <div>
              <h1>Mini GDrive</h1>
              <p className="subtitle">Distributed File Storage System</p>
            </div>
          </div>
          <div className="status-badges">
            <span className="badge badge-nodes">3 Storage Nodes</span>
            <span className="badge badge-replication">2× Replication</span>
          </div>
        </div>
      </header>

      {/* Error Banner */}
      {error && (
        <div className="error-banner" onClick={() => setError("")}>
          <span>⚠️ {error}</span>
          <span className="error-close">✕</span>
        </div>
      )}

      {/* Upload Area */}
      <section className="upload-section">
        <div
          className={`dropzone ${dragActive ? "dropzone-active" : ""} ${uploading ? "dropzone-uploading" : ""}`}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
        >
          <div className="dropzone-content">
            <div className="upload-icon">
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
            </div>
            {uploading ? (
              <p className="upload-text">{uploadProgress || "Uploading..."}</p>
            ) : (
              <>
                <p className="upload-text">
                  Drag & drop files here or{" "}
                  <label className="browse-link">
                    browse
                    <input
                      type="file"
                      multiple
                      hidden
                      onChange={(e) => handleUpload(e.target.files)}
                    />
                  </label>
                </p>
                <p className="upload-hint">
                  Files are replicated across 2 storage nodes automatically
                </p>
              </>
            )}
          </div>
        </div>
      </section>

      {/* File List */}
      <section className="files-section">
        <div className="files-header">
          <h2>Stored Files</h2>
          <span className="file-count">{files.length} file{files.length !== 1 ? "s" : ""}</span>
        </div>

        {files.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round">
                <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" />
                <polyline points="13 2 13 9 20 9" />
              </svg>
            </div>
            <p>No files uploaded yet</p>
            <p className="empty-hint">Upload your first file to get started</p>
          </div>
        ) : (
          <div className="file-list">
            {files.map((file) => (
              <div key={file.id} className="file-card">
                <div className="file-info">
                  <div className="file-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" />
                      <polyline points="13 2 13 9 20 9" />
                    </svg>
                  </div>
                  <div className="file-details">
                    <span className="file-name">{file.file_name}</span>
                    <div className="file-meta">
                      <span className="file-date">{formatDate(file.created_at)}</span>
                      <span className="file-separator">•</span>
                      <span className="file-nodes">
                        {file.storage_nodes.map((url) => getNodeLabel(url)).join(", ")}
                      </span>
                    </div>
                  </div>
                </div>
                <div className="file-actions">
                  <button
                    className="btn btn-download"
                    onClick={() => handleDownload(file.id, file.file_name)}
                    title="Download file"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                      <polyline points="7 10 12 15 17 10" />
                      <line x1="12" y1="15" x2="12" y2="3" />
                    </svg>
                    Download
                  </button>
                  <button
                    className="btn btn-delete"
                    onClick={() => handleDelete(file.id)}
                    title="Delete file"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="3 6 5 6 21 6" />
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
                    </svg>
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Architecture Info */}
      <footer className="architecture-footer">
        <div className="arch-grid">
          <div className="arch-card">
            <h3>🔄 RPC</h3>
            <p>HTTP-based remote procedure calls between services</p>
          </div>
          <div className="arch-card">
            <h3>📦 Replication</h3>
            <p>Each file stored on 2 nodes for redundancy</p>
          </div>
          <div className="arch-card">
            <h3>🔐 Sync</h3>
            <p>Async locks prevent concurrent write conflicts</p>
          </div>
          <div className="arch-card">
            <h3>📛 Naming</h3>
            <p>Maps file names to IDs and storage locations</p>
          </div>
        </div>
      </footer>
    </main>
  );
}
