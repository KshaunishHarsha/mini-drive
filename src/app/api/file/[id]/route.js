/**
 * API Gateway Route: Delete File
 * 
 * RPC: Forwards the delete request to the Metadata Server,
 * which deletes from ALL replica storage nodes and removes metadata.
 */

const METADATA_SERVER = "http://localhost:5000";

export async function DELETE(request, { params }) {
  try {
    const { id } = await params;
    const response = await fetch(`${METADATA_SERVER}/file/${id}`, {
      method: "DELETE",
    });
    const data = await response.json();
    return Response.json(data, { status: response.status });
  } catch (error) {
    console.error("Delete proxy error:", error);
    return Response.json(
      { error: "Failed to connect to metadata server" },
      { status: 502 }
    );
  }
}
