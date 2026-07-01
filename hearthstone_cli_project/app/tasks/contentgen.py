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


from google.adk.agents import LlmAgent
from google.adk.agents.context import Context
from google.adk.workflow import node
from pydantic import BaseModel, Field

from .datasync import ActiveAttendees


class EmailDraft(BaseModel):
    name: str = Field(description="Name of the attendee")
    email: str = Field(description="Email address of the attendee")
    subject: str = Field(description="Subject line of the email")
    body: str = Field(description="Body content of the email")


class EmailDrafts(BaseModel):
    drafts: list[EmailDraft] = Field(
        default_factory=list, description="List of generated email drafts"
    )


class DraftResult(BaseModel):
    subject: str = Field(description="Subject of the email")
    body: str = Field(description="Body of the email")


draft_writer = LlmAgent(
    name="draft_writer",
    model="gemini-flash-latest",
    mode="single_turn",
    instruction="""You are an expert email composer. Generate a professional, personalized email draft for the attendee.
The email should welcome them to the Hearthstone alumni gathering, highlight that they RSVP'd with either Yes or Maybe, and provide a welcoming tone.
Generate both a subject line and a body.""",
    output_schema=DraftResult,
)


@node(rerun_on_resume=True)
async def generate_content(ctx: Context, node_input: ActiveAttendees) -> EmailDrafts:
    """Generates a personalized email draft for each attendee."""
    drafts = []
    for attendee in node_input.attendees:
        prompt = f"Name: {attendee.name}, RSVP Status: {attendee.rsvp}, Email: {attendee.email}"
        # Execute the draft_writer agent for this attendee
        verdict = await ctx.run_node(draft_writer, node_input=prompt)
        # Extract results
        subject = verdict.get("subject", "Hearthstone Gathering")
        body = verdict.get(
            "body", f"Hi {attendee.name}, we look forward to seeing you!"
        )

        drafts.append(
            EmailDraft(
                name=attendee.name, email=attendee.email, subject=subject, body=body
            )
        )

    return EmailDrafts(drafts=drafts)
