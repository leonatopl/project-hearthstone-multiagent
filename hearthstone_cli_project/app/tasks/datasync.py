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

import csv
import io

from google.adk.workflow import node
from pydantic import BaseModel, Field


class Attendee(BaseModel):
    name: str = Field(description="Name of the attendee")
    email: str = Field(description="Email address of the attendee")
    rsvp: str = Field(description="RSVP response")


class ActiveAttendees(BaseModel):
    attendees: list[Attendee] = Field(
        default_factory=list, description="List of active attendees"
    )


@node
def sync_data(node_input: str) -> ActiveAttendees:
    """Parses the CSV content passed as input and filters active attendees (RSVP Yes or Maybe)."""
    from google.adk.events.event import Event
    from google.genai import types

    # Safe guard for non-CSV inputs (e.g. general test queries)
    if (
        not node_input
        or "name" not in node_input.lower()
        or "rsvp" not in node_input.lower()
    ):
        yield Event(
            content=types.Content(
                role="model",
                parts=[
                    types.Part.from_text(
                        text="Hello! Please provide a valid CSV input containing 'name,email,rsvp' headers to execute the attendee email drafting pipeline."
                    )
                ],
            )
        )
        yield Event(output=ActiveAttendees(attendees=[]))
        return

    attendees = []
    f = io.StringIO(node_input)
    reader = csv.DictReader(f)
    for row in reader:
        name = row.get("name", "").strip()
        email = row.get("email", "").strip()
        rsvp = row.get("rsvp", "").strip()
        if rsvp.lower() in ("yes", "maybe"):
            attendees.append(Attendee(name=name, email=email, rsvp=rsvp))

    yield Event(output=ActiveAttendees(attendees=attendees))
