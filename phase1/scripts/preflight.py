import importlib.util, platform, shutil, sys, json
mods=["paddle","paddleocr","mineru"]
result={
 "python":sys.version,
 "platform":platform.platform(),
 "modules":{m:bool(importlib.util.find_spec(m)) for m in mods},
 "commands":{c:shutil.which(c) for c in ["docker","nvidia-smi","mineru-kit","paddleocr"]}
}
print(json.dumps(result,ensure_ascii=False,indent=2))
