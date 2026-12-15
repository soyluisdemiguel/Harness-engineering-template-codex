"""Run an explicitly supplied local adapter. Read the README before use."""
import argparse
import json
import subprocess
import time
from pathlib import Path
from benchmark import prompts, score

cli = argparse.ArgumentParser(description="One prompt on stdin per process, one label on stdout. Example: python3 run.py es demo python3 adapter.py")
cli.add_argument("language", choices=["en", "es"])
cli.add_argument("directory", type=Path)
cli.add_argument("adapter", nargs="+")
args = cli.parse_args()
args.directory.mkdir(exist_ok=False, parents=True)
predictions = {}
with (args.directory/"events.jsonl").open("x", encoding="utf-8") as log:
    for item in prompts(args.language):
        start = time.monotonic()
        try:
            proc = subprocess.run(args.adapter, input=item["prompt"], capture_output=True,
                                  encoding="utf-8", timeout=90, check=False)
            reply = proc.stdout.strip() if proc.returncode==0 else None
        except (subprocess.TimeoutExpired, UnicodeError):
            reply = None
        predictions[item["id"]]=reply
        log.write(json.dumps(dict(id=item["id"], elapsed_s=time.monotonic()-start,
                                  language=args.language, valid=reply in ("YES","NO","UNKNOWN")))+"\n")
        log.flush()
for name, data in [("predictions",predictions), ("score",score(predictions))]:
    (args.directory/(name+".json")).write_text(json.dumps(data,indent=2), encoding="utf-8")
print(json.dumps(score(predictions), indent=2))
