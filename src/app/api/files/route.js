/**
 * API Gateway Route: List Files
 * 
 * RPC: Forwards the request to the Metadata Server's naming service
 * which returns all stored file metadata (names, IDs, storage locations).
 */

const METADATA_SERVER = "http://localhost:5000";

export async function GET() {
  try {
    const response = await fetch(`${METADATA_SERVER}/files`, {
      cache: "no-store",
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    console.error("Files list proxy error:", error);
    return Response.json(
      { error: "Failed to connect to metadata server" },
      { status: 502 }
    );
  }
}
