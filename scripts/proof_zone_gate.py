"""Check strict zone source files before Lean's transitive axiom audit."""
import pathlib
import re
import sys

def strip_comments(text):
    out=[]; i=0; depth=0; quote=False
    while i<len(text):
        if depth:
            if text.startswith("/-",i): depth+=1; i+=2
            elif text.startswith("-/",i): depth-=1; i+=2
            else:
                if text[i]=="\n": out.append("\n")
                i+=1
        elif quote:
            out.append(text[i])
            if text[i]=="\\" and i+1<len(text):
                i+=1;out.append(text[i])
            elif text[i]=='"': quote=False
            i+=1
        elif text.startswith("/-",i):
            out.append(" ");depth=1;i+=2
        elif text.startswith("--",i):
            out.append(" ");end=text.find("\n",i)
            i=len(text) if end<0 else end
        else:
            if text[i]=='"':quote=True
            out.append(text[i]);i+=1
    if depth: raise ValueError("unclosed block comment")
    return "".join(out)

def main():
    root=pathlib.Path("MPCProofs.lean")
    files=[root,*sorted(pathlib.Path("MPCProofs").rglob("*.lean"))]
    imports=set(re.findall(r"\bimport\s+([A-Za-z0-9_.]+)",strip_comments(root.read_text(encoding="utf-8"))))
    errors=[]
    for path in files:
        s=strip_comments(path.read_text(encoding="utf-8"))
        if re.search(r"\b(sorry|admit|native_decide|implemented_by|extern|axiom|unsafe)\b",s):
            errors.append(f"{path}: forbidden proof-zone token")
        if re.search(r"\bimport\s+(MPCStatements|MPCCandidates)\b",s):
            errors.append(f"{path}: imports an unverified zone")
        if path!=root and ".".join(path.with_suffix("").parts) not in imports:
            errors.append(f"{path}: add an explicit import to MPCProofs.lean")
        if path!=root and not re.search(r"(?m)^\s*namespace\s+MPCProofs(?:\.|\s|$)",s):
            errors.append(f"{path}: must define its results under namespace MPCProofs")
    if errors:
        print("\n".join(errors),file=sys.stderr);return 1
    print(f"Proof source gate: {len(files)} files; runtime axiom audit also required.")
    return 0

if __name__=="__main__":
    sys.exit(main())
