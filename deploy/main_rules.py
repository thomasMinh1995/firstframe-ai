"""Public policy and the owner's run-specific approval format. No credentials."""
import hashlib
import json
import re
from datetime import datetime, timezone

from deploy.main_sync import REPO

OWNER = 178884600
ENVIRONMENT = 31107973173
APP = {"actor_type": "Integration", "actor_id": 6268126, "bypass_mode": "always"}
MAIN_REF, TAG_REF = "refs/heads/main", "refs/tags/sync-*"
# The last two locks must permit only the designated App at promotion time.
POLICIES = {
    29775027: ("branch", MAIN_REF, ["deletion", "non_fast_forward"], []),
    29775028: ("tag", TAG_REF, ["deletion", "update"], []),
    29775029: ("branch", MAIN_REF, ["update"], [APP]),
    29775030: ("tag", TAG_REF, ["creation"], [APP]),
}


def require(condition):
    if not condition:
        raise ValueError("Promotion evidence did not match")


def versions(read, *, owner, locked=False):
    result = {}
    for rid, (target, ref, types, expected) in POLICIES.items():
        policy = read(f"rulesets/{rid}")
        require(policy["id"] == rid and policy["source_type"] == "Repository" and policy["source"] == REPO)
        require(policy["target"] == target and policy["enforcement"] == "active")
        require(policy["conditions"] == {"ref_name": {"include": [ref], "exclude": []}})
        require(sorted(rule["type"] for rule in policy["rules"]) == types)
        # Absence is acceptable only on the reader side of an authenticated approval.
        if owner or "bypass_actors" in policy:
            require(policy.get("bypass_actors") == ([] if locked else expected))
        stamp = datetime.fromisoformat(policy["updated_at"])
        require(stamp.tzinfo is not None)
        result[rid] = stamp.astimezone(timezone.utc).isoformat()
    return result


def comment(run, old, dev, tag, issued, revisions):
    require(run > 0 and old != dev and all(re.fullmatch("[0-9a-f]{40}", s) for s in (old, dev)))
    require(re.fullmatch(r"sync-[0-9]{4}\.[0-9]{2}\.[0-9]{2}\.[0-9]{3}", tag))
    # GitHub authenticates the review, not the digest. Never accept a workflow input as proof.
    scope = [REPO, OWNER, ENVIRONMENT, run, 1, old, dev, tag, issued, POLICIES, revisions]
    digest = hashlib.sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()
    return f"ff-rules-v1 {run} {issued} {digest}"
