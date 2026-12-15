import json, sys
d = json.load(sys.stdin)
if "SEGNALE-C3" in str((d.get("tool_input") or {}).get("command", "")):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "segnale di prova della seconda guardia"}}))
