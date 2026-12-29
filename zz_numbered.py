"""numbered.py <bae> <out> [frames]: a comp in which every frame says its number (text, and six bars as bits) and has an alpha of its own, as ProRes."""
import json, os, re, subprocess, sys
BAE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 48; os.makedirs(OUT, exist_ok=True)
env = {**os.environ, "BAE_HOME": os.environ.get("BAE_HOME") or os.path.join(OUT, "home")}; path = os.path.join(OUT, "Numbers.bae")
source = """var c = app.project.items.addComp("Main", 1920, 1080, 1, 4, 25);
var soft = c.layers.addSolid([0.1, 0.4, 0.9], "soft", 1920, 1080, 1, 4); soft.opacity.expression = "20 + timeToFrames(time)";
var strip = c.layers.addSolid([0, 0, 0], "strip", 1920, 200, 1, 4); strip.position.setValue([960, 980]);
for (var k = 0; k < 6; k++) { var bar = c.layers.addSolid([1, 1, 1], "bit " + k, 300, 160, 1, 4); bar.position.setValue([160 + 320 * k, 980]); bar.opacity.expression = "Math.floor(timeToFrames(time) / " + Math.pow(2, k) + ") %% 2 == 1 ? 100 : 0"; }
var t = c.layers.addText("0"); t.property("ADBE Text Properties").property("ADBE Text Document").expression = "'frame ' + timeToFrames(time)"; t.position.setValue([300, 400]); t.scale.setValue([400, 400]);
app.project.bitsPerChannel = 16; app.project.save(new File(%s)); "SAYS " + c.numLayers;""" % json.dumps(path.replace("\\", "/"))
ask = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "numbers", "version": "1"}}}, {"jsonrpc": "2.0", "method": "notifications/initialized"}, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "script_run", "arguments": {"source": source}}}]
agent = subprocess.Popen([BAE, "mcp", path, "--create", "--permission", "any-layer"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env); said = None
for one in ask:
    agent.stdin.write(json.dumps(one).encode() + b"\n"); agent.stdin.flush()
    while one.get("id") and (line := agent.stdout.readline()):
        answer = json.loads(line)
        if answer.get("id") == one["id"]: said = answer; break
agent.stdin.close(); agent.wait(60); print("made:", json.dumps(said)[-260:], flush=True)
for f, alpha in (("prores", None), ("prores4444", "straight"), ("prores-proxy", None)):
    name = "numbers-" + f; p = subprocess.run([BAE, "render", path, "--comp", "Main", "--frames", f"0-{N - 1}", "-f", f, "-o", os.path.join(OUT, name + ".mov"), "--json", *(["--alpha", alpha] if alpha else [])], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=400)
    print(f"{name}: exit {p.returncode}, {os.path.getsize(os.path.join(OUT, name + '.mov'))} bytes {p.stderr[-300:] if p.returncode else ''}", flush=True)
