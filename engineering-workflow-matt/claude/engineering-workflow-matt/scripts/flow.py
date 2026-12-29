"""Run from the project root. Only the Python standard library is needed."""
import argparse, datetime, json, re, hashlib, os, tempfile, fcntl
from pathlib import Path

stages = dict(spec="scope acceptance boundaries", design="interfaces decisions risks",
              tasks="coverage dependencies verification", tests="tickets red_green regression",
              review="standards spec blockers checks", delivery="acceptance handoff")
human = {"spec", "design", "tasks", "delivery"}
p = argparse.ArgumentParser()
p.add_argument("id")
p.add_argument("action", choices=["init","status","submit","approve","reopen","note"])
p.add_argument("args", nargs="*")
a = p.parse_args()
def require(ok, msg):
    if not ok:
        raise SystemExit(msg)
require(re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}",a.id), "Invalid workflow ID")
root = Path("docs/workflows") / a.id
require(root.resolve() == Path.cwd()/root, "Unexpected symlink in workflow path")
file = root/"state.json"
if a.action == "init":
    root.mkdir(parents=True, exist_ok=True)
require(root.is_dir(), "Unknown workflow")
lock = os.open(root, os.O_RDONLY)
fcntl.flock(lock, fcntl.LOCK_EX)
def digest(stage):
    path = root/(stage+".md")
    require(path.is_file() and not path.is_symlink() and path.read_text().strip(), f"Missing or empty {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()
def current():
    return next((s for s in stages if s not in state["passed"]), "done")
if a.action == "init":
    require(not any(root.iterdir()), "Existing workflow, use status")
    state = dict(passed={},pending=None,history=[])
else:
    require(file.is_file() and not file.is_symlink(), "Missing state")
    state = json.loads(file.read_text())
s = current()
args = a.args
if a.action == "reopen":
    require(len(args)==2 and args[0] in [*state["passed"],s] and args[0] in stages and args[1].strip(), "reopen STAGE REASON")
    for name in list(stages)[list(stages).index(args[0]):]:
        state["passed"].pop(name,None)
    state["pending"]=None
elif a.action == "note":
    require(len(args)==1 and args[0].strip(),"note TEXT")
else:
    for name, value in state["passed"].items():
        require(digest(name)==value, f"Changed evidence, reopen {name}")
    if a.action == "submit":
        require(args and args[0]==s and s in stages and not state["pending"], f"Cannot submit. Current stage {s}")
        evidence = digest(s)
        expected = {k+"=pass" for k in stages[s].split()}
        require(set(args[1:])==expected and len(args)==1+len(expected), "Required checks "+str(sorted(expected)))
        if s in human:
            state["pending"]=evidence
        else:
            state["passed"][s]=evidence
    elif a.action == "approve":
        require(len(args)==3 and args[0]==s and state["pending"] and args[1]==state["pending"] and args[2].strip(), "approve STAGE FULL_DIGEST USER_QUOTE")
        require(digest(s)==state["pending"], "Draft changed, reopen and request confirmation again")
        state["passed"][s]=state["pending"]
        state["pending"]=None
if a.action!="status":
    state["history"].append([datetime.datetime.now(datetime.timezone.utc).isoformat(),s,a.action,args,state["pending"] or state["passed"].get(s)])
    with tempfile.NamedTemporaryFile(mode="w",dir=root,delete=False) as tmp:
        json.dump(state,tmp,ensure_ascii=False,indent=2)
    os.replace(tmp.name,file)
s=current()
print(root, s, "pending",state["pending"],"checks",stages.get(s,""))
print(json.dumps(state["history"][-3:],ensure_ascii=False))
if state["pending"]:
    require(digest(s)==state["pending"],"Draft changed, reopen "+s)
