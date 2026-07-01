# Project Hearthstone: Multi-Agent Alumni Network Orchestration

An advanced exploration into decoupled AI workflows, comparing **Human-in-the-Loop Visual Engineering** against an **Automation Google-Agents-CLI Skills Framework** approach. Built as a final project for the Kaggle AI Agents Intensive.

---

##  Repository Structure

```text
├── hearthstone_project/         # Approach 1: Human-in-the-Loop (Antigravity 2.0 GUI)
│   ├── .antigravity/            # Agent visual layout configuration
│   ├── core_agent/              # Orchestrator and isolated subagent Python files
│   └── data/                    # Local Mock Database (alumni_list.csv)
│
└── hearthstone_cli_project/     # Approach 2: Enterprise Automation (Google-Agents-CLI Skills)
    ├── agents-cli-manifest.yaml # Platform-agnostic unified YAML workflow manifest
    ├── app/                     # Production code running on Google's InMemoryRunner
    ├── data/                    # Local Database anchored via standard MCP Server
    ├── Dockerfile               # Containerization asset for cloud deployment
    └── pyproject.toml           # Explicit project dependency mappings
