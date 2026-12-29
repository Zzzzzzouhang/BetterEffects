"""Exports a comp with soft alpha, text, ramps and sound in every ProRes format and as 16 bit PNG, with a packaged BAE.

    python prores_export.py <bae> <out folder> [frames]
"""
import json, math, os, re, struct, subprocess, sys, time
BAE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 10; os.makedirs(OUT, exist_ok=True)
env = {**os.environ, "BAE_HOME": os.environ.get("BAE_HOME") or os.path.join(OUT, "home")}
wav = os.path.join(OUT, "tone.wav"); S = 48000; n = 2 * S
pcm = b"".join(struct.pack("<hh", int(12000 * math.sin(i * 0.05)), int(9000 * math.sin(i * 0.031))) for i in range(n))
open(wav, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 2, S, S * 4, 4, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
path = os.path.join(OUT, "ProRes.bae"); q = lambda p: json.dumps(p.replace("\\", "/"))
source = """var c = app.project.items.addComp("Main", 1920, 1080, 1, 2, 25);
var back = c.layers.addSolid([0.1, 0.3, 0.8], "back", 1920, 1080, 1, 2); var ramp = back.property("ADBE Effect Parade").addProperty("ADBE Ramp"); ramp.property(2).setValue([1, 0.1, 0.2]); ramp.property(4).setValue([0, 0.8, 1]); back.opacity.setValue(60);
var disc = c.layers.addSolid([1, 0.55, 0.05], "disc", 900, 900, 1, 2); var m = disc.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); var s = new Shape(); var k = 248.5; s.vertices = [[450, 0], [0, 450], [450, 900], [900, 450]]; s.inTangents = [[k, 0], [0, -k], [-k, 0], [0, k]]; s.outTangents = [[-k, 0], [0, k], [k, 0], [0, -k]]; s.closed = true;
m.property("ADBE Mask Shape").setValue(s); m.property("ADBE Mask Feather").setValue([160, 160]); disc.position.setValueAtTime(0, [600, 540]); disc.position.setValueAtTime(1, [1300, 540]);
var hole = back.property("ADBE Mask Parade").addProperty("ADBE Mask Atom"); var h = new Shape(); h.vertices = [[100, 100], [100, 980], [1820, 980], [1820, 100]]; h.closed = true; hole.property("ADBE Mask Shape").setValue(h);
var t = c.layers.addText("ProRes 4444 test"); t.position.setValue([320, 600]); 
c.layers.add(app.project.importFile(new ImportOptions(new File(%s))));
app.project.bitsPerChannel = 16; app.project.save(new File(%s)); "SAYS " + c.numLayers;""" % (q(wav), q(path))
subprocess.run(["rm", "-rf", path]) if os.name != "nt" else None
ask = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "prores", "version": "1"}}}, {"jsonrpc": "2.0", "method": "notifications/initialized"},
       {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "script_run", "arguments": {"source": source}}}]
agent = subprocess.Popen([BAE, "mcp", path, "--create", "--permission", "any-layer"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env); said = None
for one in ask:
    agent.stdin.write(json.dumps(one).encode() + b"\n"); agent.stdin.flush()
    while one.get("id") and (line := agent.stdout.readline()):
        answer = json.loads(line)
        if answer.get("id") == one["id"]: said = answer; break
agent.stdin.close(); agent.wait(60); print("made:", re.sub(r"\\", "", json.dumps(said))[-420:], flush=True)
jobs = [("prores-proxy", None), ("prores-lt", None), ("prores422", None), ("prores", None), ("prores4444", "straight"), ("prores4444", "premultiplied"), ("prores4444", "background"), ("prores4444-xq", "straight"), ("png", "straight"), ("png", "background")]
for f, alpha in jobs:
    name = f + (f"-{alpha}" if alpha else ""); out = os.path.join(OUT, name + ("_####.png" if f == "png" else ".mov")); began = time.time()
    p = subprocess.run([BAE, "render", path, "--comp", "Main", "--frames", f"0-{N - 1}", "-f", f, "-o", out, "--json", *(["--alpha", alpha] if alpha else []), *(["--bits", "16"] if f == "png" else [])], capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=300)
    size = sum(os.path.getsize(os.path.join(OUT, e)) for e in os.listdir(OUT) if e.startswith(name + ("_" if f == "png" else ".mov")))
    fps = re.search(r'"throughput"[^}]*', p.stdout); print(f"{name}: exit {p.returncode}, {size} bytes, {time.time() - began:.1f} s {fps.group(0)[:160] if fps else ''} {(p.stderr[-300:] if p.returncode else '')}", flush=True)
