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

import os

import google.auth
from google.adk.apps import App
from google.adk.workflow import START, Workflow

from .tasks.contentgen import generate_content
from .tasks.datasync import sync_data
from .tasks.securitygate import evaluate_drafts

try:
    _, project_id = google.auth.default()
except Exception:
    project_id = "hearthstone-cli-project"

os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# Define the sequential pipeline workflow
hearthstone_pipeline = Workflow(
    name="hearthstone_pipeline",
    edges=[
        (START, sync_data),
        (sync_data, generate_content),
        (generate_content, evaluate_drafts),
    ],
    description="A sequential pipeline that syncs data, generates email drafts, and verifies them for privacy.",
)

# Export the app pointing to the workflow as root agent
app = App(
    root_agent=hearthstone_pipeline,
    name="app",
)

# Alias for backwards compatibility with tests
root_agent = hearthstone_pipeline
