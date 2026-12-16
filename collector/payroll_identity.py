"""Audit exact civil-name correspondence, without exposing identities or amounts in logs."""
from collections import Counter,defaultdict
from collector.payroll import norm

def key(name):
    return " ".join(norm(name).split())

def audit_identity(snapshots, candidates):
    """TSE candidacy establishes a name link, not tenure or a publishable pay indicator."""
    index=defaultdict(set)
    for r in candidates["records"]:
        if r.get("status")=="exact_candidate_match":
            index[key(r["legal_name"])].add(r["profile_url"])
            for variant in r.get("official_name_variants",[]):
                if variant.get("source")==r["profile_url"] and variant.get("name"):
                    index[key(variant["name"])].add(r["profile_url"])
    months=set()
    registrations=defaultdict(set)
    profile_registrations=defaultdict(set)
    rows=[]
    for s in snapshots:
        month=s["competence"]
        if month in months:
            raise ValueError("Competência duplicada na auditoria")
        months.add(month)
        for r in s["records"]:
            registration=r["employee_key"]
            name=key(r["name"])
            registrations[registration].add(name)
            options=index.get(name,set())
            profile=next(iter(options)) if len(options)==1 else None
            if profile:
                profile_registrations[profile].add(registration)
            rows.append((month,registration,profile,len(options)))
    # Any repeated candidate-profile in a single competence remains ambiguous.
    repeated=Counter((m,p) for m,_,p,_ in rows if p)
    overview=[]
    matched_profiles=set()
    for month in sorted(months):
        month_rows=[r for r in rows if r[0]==month]
        counts=Counter()
        for m,reg,profile,n in month_rows:
            if not n:
                counts["unmatched"]+=1
            elif n!=1 or len(registrations[reg])!=1 or repeated[m,profile]!=1:
                counts["ambiguous"]+=1
            else:
                counts["exact_candidate_name_match"]+=1
                matched_profiles.add(profile)
        overview.append({"competence":month,"records":len(month_rows),
            "exact_candidate_name_matches":counts["exact_candidate_name_match"],
            "unmatched":counts["unmatched"],"ambiguous":counts["ambiguous"]})
    return {"monthly_identity_coverage":overview,"matched_distinct_profiles":len(matched_profiles),
        "registrations_with_name_conflict":sum(len(v)>1 for v in registrations.values()),
        "profiles_with_multiple_registrations":sum(len(v)>1 for v in profile_registrations.values()),
        "candidate_source":candidates["source"],"candidate_source_sha256":candidates["sha256"],
        "tenure_audit_complete":False,"validated_for_publication":False}
