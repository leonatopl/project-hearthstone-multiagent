# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import asyncio
import json
import os

from google.adk.runners import InMemoryRunner
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.agent import app


async def pull_data_via_mcp() -> str:
    """Starts the filesystem MCP server and reads data/alumni_list.csv."""
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    server_params = StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem", project_root],
    )

    print("Connecting to local filesystem MCP server...")
    try:
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                # Path is relative to the filesystem roots registered by the MCP server
                # The server registers the project_root as a root
                csv_path = os.path.join("data", "alumni_list.csv")
                print(f"Calling MCP read_file tool for: {csv_path}")
                result = await session.call_tool(
                    "read_file", arguments={"path": csv_path}
                )

                if result and result.content:
                    print("CSV data pulled successfully via MCP.")
                    return result.content[0].text
    except Exception as e:
        print(f"MCP server execution failed: {e}")
        print("Falling back to direct file read...")

    # Direct fallback read
    direct_path = os.path.join(project_root, "data", "alumni_list.csv")
    if os.path.exists(direct_path):
        with open(direct_path, encoding="utf-8") as f:
            return f.read()

    raise FileNotFoundError(f"Could not read alumni CSV file at: {direct_path}")


async def run_pipeline():
    # Check if credentials or API keys are available
    gcp_creds_exist = False
    try:
        import google.auth

        google.auth.default()
        gcp_creds_exist = True
    except Exception:
        pass

    use_mock = not gcp_creds_exist and not os.environ.get("GOOGLE_API_KEY")

    if use_mock:
        print("WARNING: No Google Cloud credentials or GOOGLE_API_KEY found.")
        print("Running in SIMULATION mode (mocking Gemini LLM responses)...")
        import re
        from unittest.mock import patch

        from google.adk.events.event import Event

        async def mock_llm_run_async(self, ctx):
            # Extract input text from the last session event
            input_text = ""
            if ctx.session and ctx.session.events:
                last_event = ctx.session.events[-1]
                if last_event.content and last_event.content.parts:
                    input_text = "".join(
                        part.text for part in last_event.content.parts if part.text
                    )

            if self.name == "draft_writer":
                name = "Attendee"
                match = re.search(r"Name:\s*([^,\n]+)", input_text)
                if match:
                    name = match.group(1).strip()
                yield Event(
                    output={
                        "subject": f"Welcome to the Hearthstone Gathering, {name}!",
                        "body": f"Hi {name},\n\nWe are thrilled to welcome you to our upcoming Hearthstone alumni gathering. Your RSVP has been noted. We look forward to catching up!\n\nBest regards,\nOrganizing Committee",
                    }
                )
            elif self.name == "gate_agent":
                yield Event(
                    output={
                        "passed": True,
                        "reason": "No privacy metadata leaks detected in the generated draft.",
                    }
                )

        patcher = patch("google.adk.agents.LlmAgent.run_async", mock_llm_run_async)
        patcher.start()

    # 1. Pull CSV data via MCP
    csv_content = await pull_data_via_mcp()

    # 2. Setup the runner
    runner = InMemoryRunner(app=app)
    session = await runner.session_service.create_session(
        app_name=app.name, user_id="admin-user"
    )

    # 3. Run the workflow
    print("\nStarting pipeline execution...")

    final_output = None
    async for event in runner.run_async(
        user_id="admin-user",
        session_id=session.id,
        new_message=types.Content(
            role="user", parts=[types.Part.from_text(text=csv_content)]
        ),
    ):
        # Dump structured observation log for the event
        event_dict = event.model_dump(exclude_none=True)
        print(f"Observation Log: {json.dumps(event_dict, default=str)}")
        if event.output is not None:
            final_output = event.output

    print("\nPipeline execution complete!")
    print("Results:")
    print(json.dumps(final_output, indent=2))


if __name__ == "__main__":
    import nest_asyncio

    nest_asyncio.apply()

    asyncio.run(run_pipeline())
