import json
import csv
import os

class AlumniMCPServer:
    """A mock Model Context Protocol (MCP) server providing secure tools to access alumni records."""
    
    def __init__(self, file_path):
        self.file_path = file_path

    def get_tool_manifest(self):
        """Exposes available capabilities to the Antigravity agent system framework."""
        return {
            "tools": [
                {
                    "name": "fetch_filtered_attendees",
                    "description": "Securely reads the alumni database and filters records based on positive RSVP status.",
                    "input_schema": {
                        "type": "object",
                        "properties": {}
                    }
                }
            ]
        }

    def call_tool(self, tool_name, arguments=None):
        """Executes a protocol tool request."""
        if tool_name == "fetch_filtered_attendees":
            return self._fetch_filtered_attendees()
        else:
            raise ValueError(f"Unknown MCP tool: {tool_name}")

    def _fetch_filtered_attendees(self):
        if not os.path.exists(self.file_path):
            return {"status": "error", "message": f"Database file not found at {self.file_path}"}
            
        filtered_records = []
        # 'utf-8-sig' handles hidden Windows formatting characters smoothly
        with open(self.file_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            # Clean up headers to remove any hidden spaces
            reader.fieldnames = [field.strip() for field in reader.fieldnames] if reader.fieldnames else []
            
            for row in reader:
                rsvp = row.get("RSVP_Status", "").strip()
                if rsvp in ["Yes", "Maybe"]:
                    filtered_records.append({
                        "Name": row.get("Name") or row.get("name"),
                        "Location": row.get("Location") or row.get("location"),
                        "Industry": row.get("Industry") or row.get("industry"),
                        "Special_Notes": row.get("Special_Notes") or row.get("special_notes")
                    })
        return {"status": "success", "data": filtered_records}

if __name__ == "__main__":
    server = AlumniMCPServer(os.path.join("data", "alumni_list.csv"))
    print("--- MCP SERVER TOOL MANIFEST ---")
    print(json.dumps(server.get_tool_manifest(), indent=2))
    print("\n--- EXECUTING MCP TOOL: fetch_filtered_attendees ---")
    print(json.dumps(server.call_tool("fetch_filtered_attendees"), indent=2))