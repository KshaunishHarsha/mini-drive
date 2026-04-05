/**
 * API Gateway Route: Download File
 * 
 * RPC: Forwards the download request to the Metadata Server,
 * which resolves the file ID to a storage node (naming service)
 * and fetches from an available replica (replication failover).
 */

const METADATA_SERVER = "http://localhost:5000";

export async function GET(request, { params }) {
  try {
    const { id } = await params;
    const response = await fetch(`${METADATA_SERVER}/download/${id}`);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return Response.json(
        { error: errorData.detail || "Download failed" },
        { status: response.status }
      );
    }

    // Stream the file back to the client
    const headers = new Headers();
    const contentDisposition = response.headers.get("content-disposition");
    if (contentDisposition) {
      headers.set("Content-Disposition", contentDisposition);
    }
    headers.set(
      "Content-Type",
      response.headers.get("content-type") || "application/octet-stream"
    );

    return new Response(response.body, {
      status: 200,
      headers,
    });
  } catch (error) {
    console.error("Download proxy error:", error);
    return Response.json(
      { error: "Failed to connect to metadata server" },
      { status: 502 }
    );
  }
}
