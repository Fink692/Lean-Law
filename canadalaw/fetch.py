"""Fetch the pinned public Justice repository without overwriting existing files."""
from __future__ import annotations
import argparse,subprocess
from pathlib import Path

REVISION="855cdfc65207a6906c414e09a77d7f93267c5356"
URL="https://github.com/justicecanada/laws-lois-xml.git"

def fetch(destination:Path):
    if destination.exists():
        raise FileExistsError(f"Destination exists: {destination}; choose a new location.")
    destination.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["git","init",str(destination)],check=True)
    subprocess.run(["git","-C",str(destination),"remote","add","origin",URL],check=True)
    subprocess.run(["git","-C",str(destination),"fetch","--depth","1","origin",REVISION],check=True)
    subprocess.run(["git","-C",str(destination),"checkout","--detach","FETCH_HEAD"],check=True)
    actual=subprocess.check_output(["git","-C",str(destination),"rev-parse","HEAD"],text=True).strip()
    if actual!=REVISION:raise RuntimeError("Retrieved unexpected Git revision")
    return actual

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--destination",type=Path,default=Path("data/source/justice"))
    print(fetch(p.parse_args().destination))
