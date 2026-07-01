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

from .contentgen import EmailDrafts


class SecurityCheckResult(BaseModel):
    passed: bool = Field(description="Whether the draft passed the security check")
    reason: str = Field(description="Reason for pass or fail verdict")


class VerifiedDraft(BaseModel):
    name: str = Field(description="Name of the attendee")
    email: str = Field(description="Email address of the attendee")
    subject: str = Field(description="Subject line of the email")
    body: str = Field(description="Body content of the email")
    security_check: SecurityCheckResult = Field(description="Security check results")


class VerifiedDrafts(BaseModel):
    results: list[VerifiedDraft] = Field(
        default_factory=list, description="List of verified email drafts"
    )


class GateVerdict(BaseModel):
    passed: bool = Field(description="True if safe, False if privacy leaks detected")
    reason: str = Field(description="Detailed reason for the verdict")


gate_agent = LlmAgent(
    name="gate_agent",
    model="gemini-flash-latest",
    mode="single_turn",
    instruction="""Analyze the email draft for private metadata leaks (like private phone numbers, physical addresses, database IDs, or confidential credentials).
Output passed=True if it is safe, passed=False if there is a leak, and a detailed reason.""",
    output_schema=GateVerdict,
)


@node(rerun_on_resume=True)
async def evaluate_drafts(ctx: Context, node_input: EmailDrafts) -> VerifiedDrafts:
    """Evaluates generated drafts to ensure no privacy leaks occur."""
    results = []
    for draft in node_input.drafts:
        prompt = f"Subject: {draft.subject}\nBody: {draft.body}"
        verdict = await ctx.run_node(gate_agent, node_input=prompt)

        results.append(
            VerifiedDraft(
                name=draft.name,
                email=draft.email,
                subject=draft.subject,
                body=draft.body,
                security_check=SecurityCheckResult(
                    passed=verdict.get("passed", True),
                    reason=verdict.get("reason", "No privacy issues found."),
                ),
            )
        )

    return VerifiedDrafts(results=results)
