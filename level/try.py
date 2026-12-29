# Only in the test build, never in the branch: BAE_TRY_CARD="NVIDIA GeForce RTX 4060|8188" is what the first-run window and Preferences take for the card, so that they can be looked at on a machine without one.
import re
def edit(f,rs):
    s=open(f,encoding='utf-8').read()
    for a,b in rs:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(f,'w',encoding='utf-8',newline='\n').write(s)
edit('crates/bae-gpu/src/memory.rs',[("    let ram = bae_platform::memory::total_bytes().unwrap_or(0);\n    on(","""    let tried = std::env::var("BAE_TRY_CARD").ok();
    let tried = tried.and_then(|t| t.split('|').nth(1)?.parse::<u64>().ok());
    let kind = tried.map_or(kind, |mib| Kind::Card(mib << 20));
    let ram = bae_platform::memory::total_bytes().unwrap_or(0);
    on(""")])
edit('apps/bae/src/ui/workspace.rs',[("        self.graphics_cards = (names, gpu.adapter_info().name.clone());","""        self.graphics_cards = (names, gpu.adapter_info().name.clone());
        if let Some(name) = std::env::var("BAE_TRY_CARD").ok().and_then(|t| Some(t.split('|').next()?.to_owned())) {
            self.graphics_cards = (vec![name.clone()], name);
        }""")])
