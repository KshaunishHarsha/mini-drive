/**
 * API Gateway Route: Upload File
 * 
 * RPC: Forwards the multipart file upload from the frontend
 * to the Metadata Server, which handles replication to storage nodes.
 */

const METADATA_SERVER = "http://localhost:5000";

export async function POST(request) {
  try {
    const formData = await request.formData();

    const response = await fetch(`${METADATA_SERVER}/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    console.error("Upload proxy error:", error);
    return Response.json(
      { error: "Failed to connect to metadata server" },
      { status: 502 }
    );
  }
}
