"""walk.py <bae.exe> <out> first|page|low: the performance levels in the real window (Windows). Only for a computer nobody uses."""
import glob,hashlib,json,os,subprocess,sys,time
sys.path.insert(0,os.path.join(os.getcwd(),'tools','windows'))
from bae_window import Bae,Results,until,press  # noqa: E402
exe,out,part=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]),sys.argv[3]; os.makedirs(out,exist_ok=True); results=Results()
def prefs(bae):
    for f in glob.glob(os.path.join(bae.home,'**','preferences.json'),recursive=True): return json.load(open(f,encoding='utf-8')).get('data',{})
    return {}
def shrink(bae):
    # 1:1, but not over a megabyte: the window's part only.
    from PIL import Image
    for f in glob.glob(os.path.join(out,'*.png')):
        im=Image.open(f).convert('RGB'); im.quantize(256,dither=0).save(f)
def level(bae): return prefs(bae).get('memory_cpu.performance_level')
if part=='first':
    os.environ.update(BAE_LANG='zh-CN',BAE_FIRST_START='1',BAE_TRY_CARD='NVIDIA GeForce RTX 4060|8188')
    bae=Bae(exe,out); until(bae.endpoint,90,'endpoint'); bae.front(); time.sleep(12); bae.shot('first_4060'); bae.prepared(120); bae.shot('first_4060_later')
    press(0x28); press(0x28); time.sleep(2); bae.shot('second_row'); press(0x26); press(0x26); time.sleep(1)
    press(0x0D); ok=until(lambda: prefs(bae).get('memory_cpu.performance_level_asked') is True,30,None); time.sleep(3); bae.shot('after_enter')
    results.add(bool(ok),f"answered with Enter: {level(bae)}, asked {prefs(bae).get('memory_cpu.performance_level_asked')}")
    from use_mouse import Mouse
    bae.tool('script_run',source='app.newProject();"new"'); time.sleep(2); m=Mouse(bae,'')
    try: m.menu('编辑\\(E\\)','首选项(F)','内存和 CPU...'); time.sleep(4); bae.shot('preferences')
    except Exception as e: results.add(False,f'Preferences did not open: {e!r}'); bae.shot('no_preferences')
    home=bae.home; bae.process.kill(); time.sleep(2)
    again=Bae(exe,out+'-again',home=home); os.makedirs(out+'-again',exist_ok=True); until(again.endpoint,90,'endpoint'); again.front(); time.sleep(12); again.shot('again'); again.process.kill()
    os.environ.pop('BAE_TRY_CARD'); none=Bae(exe,out+'-none'); until(none.endpoint,90,'endpoint'); none.front(); time.sleep(12); none.shot('no_card'); none.process.kill()
    for d in ('-again','-none'):
        for f in glob.glob(out+d+'/*.png'): os.replace(f,os.path.join(out,'z'+d[1:]+'_'+os.path.basename(f)))
    shrink(bae)
if part=='low':
    # The same frames with every level have to be the same bytes; how fast it plays without a graphics card.
    scene=os.path.join(out,'scene.bae'); home=os.path.join(out,'h'); env={**os.environ,'BAE_HOME':home}
    js="""app.newProject();var c=app.project.items.addComp('Main',1920,1080,1,4,25);var b=c.layers.addSolid([0.1,0.2,0.4],'ground',1920,1080,1,4);
    for(var i=0;i<12;i++){var s=c.layers.addShape();s.name='s'+i;var g=s.property('ADBE Root Vectors Group').addProperty('ADBE Vector Group').property('ADBE Vectors Group');var e=g.addProperty('ADBE Vector Shape - Ellipse');e.property('ADBE Vector Ellipse Size').setValue([200+i*30,200+i*20]);var f=g.addProperty('ADBE Vector Graphic - Fill');f.property('ADBE Vector Fill Color').setValue([i/12,1-i/12,0.5,1]);
    s.property('ADBE Transform Group').property('ADBE Position').setValuesAtTimes([0,4],[[200+i*120,300],[1700-i*120,800]]);s.opacity.setValue(70);if(i%3==0){s.property('ADBE Effect Parade').addProperty('ADBE Gaussian Blur 2').property(1).setValue(20+i)}}
    var t=c.layers.addText('BAE');t.property('ADBE Transform Group').property('ADBE Position').setValue([900,540]);app.project.save(new File('%s'));'MADE '+c.numLayers"""%scene.replace('\\','/')
    p=subprocess.Popen([exe,'mcp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env)
    def ask(i,m,q):
        p.stdin.write((json.dumps({'jsonrpc':'2.0','id':i,'method':m,'params':q})+'\n').encode()); p.stdin.flush()
        while True:
            r=json.loads(p.stdout.readline())
            if r.get('id')==i: return r
    ask(1,'initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'x','version':'1'}}); print(json.dumps(ask(2,'tools/call',{'name':'script_run','arguments':{'source':js}}))[:200]); p.stdin.close(); p.wait(30)
    sums={}
    for l in ('low','medium','high','very_high','ultra'):
        o=os.path.join(out,'e-'+l); os.makedirs(o,exist_ok=True); t=time.time()
        q=subprocess.run([exe,'render',scene,'-c','Main','--frames','0-23','--json','-o',os.path.join(o,'f_####.png').replace('\\','/')],env={**env,'BAE_LEVEL':l},capture_output=True)
        s=hashlib.sha256(); fs=sorted(glob.glob(o+'/*.png')); [s.update(open(f,'rb').read()) for f in fs]; sums[l]=(len(fs),s.hexdigest()[:16]); print('export',l,q.returncode,sums[l],round(time.time()-t,1),'s',flush=True)
    results.add(len(set(sums.values()))==1 and sums['low'][0]==24,'every level exports the same bytes')
    for l in ('low','high'):
        q=subprocess.run([exe,scene],env={**env,'BAE_LEVEL':l,'BAE_PLAY_REPORT':'14','BAE_PLAY_COMP':'Main','BAE_LANG':'zh-CN'},capture_output=True,timeout=150); r=q.stdout.decode('utf-8','replace'); print('play',l,q.returncode,r.split('\n')[0][:200],flush=True)
        results.add('pictures/s' in r,f'plays without a graphics card, {l}')
    os.environ.update(BAE_LANG='zh-CN',BAE_LEVEL='low'); bae=Bae(exe,out,{'startup_repair.enable_home_screen':False}); until(bae.endpoint,90,'endpoint'); bae.prepared(200); bae.front()
    from bae_window import open_project
    try:
        open_project(bae,scene); time.sleep(5); bae.shot('low_still'); press(0x20); time.sleep(5); bae.shot('low_plays'); press(0x20); time.sleep(3); bae.shot('low_stopped')
    except Exception as e: results.add(False,f'the window walk: {e!r}'); bae.shot('low_failed')
    bae.process.kill(); shrink(bae)
print('RESULT failed:',results.failed,flush=True); sys.exit(1 if results.failed else 0)
