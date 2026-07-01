"""
Master Coordinator of Project Hearthstone
Parses the agent configuration, orchestrates Subagents A, B, and C,
and outputs a compiled report of audited communication drafts.
"""

import os
import json
from datetime import datetime

# Import subagents
from core_agent.subagent_a_datasync import get_active_alumni
from core_agent.subagent_b_contentgen import draft_email_for_alumnus
from core_agent.subagent_c_securitygate import audit_draft

def load_config(config_path: str = ".antigravity/agent_config.json") -> dict:
    """
    Loads agent configuration parameters.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

def run_orchestration(config_path: str = ".antigravity/agent_config.json", csv_path: str = "data/alumni_list.csv", output_path: str = "data/final_communications.json") -> dict:
    """
    Runs the complete Hearthstone Orchestrator pipeline.
    """
    print("=" * 60)
    print("STARTING HEARTHSTONE ORCHESTRATION PIPELINE")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 60)

    # 1. Load config
    config = load_config(config_path)
    agent_name = config.get("agent_name", "Hearthstone Orchestrator")
    mode = config.get("orchestration_mode", "sequential")
    system_inst = config.get("system_instructions", "")
    
    print(f"Agent Name: {agent_name}")
    print(f"Orchestration Mode: {mode}")
    print(f"System Instructions: {system_inst}\n")

    # Get individual subagent instructions from config
    subagents_config = {sa["name"]: sa for sa in config.get("subagents", [])}
    b_instructions = subagents_config.get("Subagent_B_ContentGen", {}).get("instructions", "")

    # 2. Run Subagent A: Data Sync
    print("[1/3] Running Subagent_A_DataSync...")
    try:
        active_alumni = get_active_alumni(csv_path)
        print(f"Successfully retrieved {len(active_alumni)} active records (RSVP Yes/Maybe).\n")
    except Exception as e:
        print(f"Fatal error running Subagent A: {e}")
        return {"status": "error", "message": str(e)}

    # 3. Run Subagent B & C for each active alumnus
    comms_report = []
    
    for idx, alumnus in enumerate(active_alumni, 1):
        name = alumnus["Name"]
        print(f"--- Processing Alumnus {idx}/{len(active_alumni)}: {name} ({alumnus['Location']}) ---")
        
        # Run Subagent B: Content Gen
        print("  Invoking Subagent_B_ContentGen for drafting...")
        raw_draft = draft_email_for_alumnus(alumnus, prompt_instruction=b_instructions)
        print(f"  Draft generated ({len(raw_draft)} characters).")

        # Run Subagent C: Security Gate
        print("  Invoking Subagent_C_SecurityGate for privacy audit...")
        is_safe, sanitized_draft, violations = audit_draft(raw_draft, alumnus)
        
        if is_safe:
            print("  Audit status: PASSED (Clean)")
        else:
            print(f"  Audit status: WARNING - {len(violations)} security/privacy issue(s) detected and corrected:")
            for viol in violations:
                print(f"    - {viol}")
        
        comms_report.append({
            "alumnus": alumnus,
            "raw_draft": raw_draft,
            "sanitized_draft": sanitized_draft,
            "is_safe": is_safe,
            "violations_found": violations
        })
        print()

    # 4. Save results
    output_data = {
        "metadata": {
            "orchestrated_by": agent_name,
            "timestamp": datetime.now().isoformat(),
            "records_processed": len(active_alumni)
        },
        "communications": comms_report
    }

    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        print(f"[3/3] Orchestration complete. Output written to: {output_path}")
    except Exception as e:
        print(f"Error saving output file: {e}")

    print("=" * 60)
    print("PIPELINE RUN FINISHED SUCCESSFULLY")
    print("=" * 60)
    return output_data

if __name__ == "__main__":
    # Resolve paths relative to project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    config_file = os.path.join(project_root, ".antigravity", "agent_config.json")
    csv_file = os.path.join(project_root, "data", "alumni_list.csv")
    output_file = os.path.join(project_root, "data", "final_communications.json")
    
    run_orchestration(config_file, csv_file, output_file)
