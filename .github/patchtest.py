import sys
p='apps/bae/src/acceptance/menus.rs'; s=open(p,encoding='utf-8').read()
s=s.replace('''        focus_panel(&mut h, anchor, offset);
        let layers = h.state().layers().len();''','''        println!("ANCHOR {anchor} at {:?}", find_anchor(&h, anchor));
        focus_panel(&mut h, anchor, offset);
        println!("  after the click: focus {:?}, playing {}, selected {:?}", h.ctx.memory(|m| m.focused()), h.state().is_playing(), h.state().session().lock().selected_layers);
        let layers = h.state().layers().len();''',1)
open(p,'w',encoding='utf-8').write(s)
p='apps/bae/src/acceptance/mod.rs'; s=open(p,encoding='utf-8').read()
s=s.replace('''    assert!(dialog_open(h), "Cmd+Y opened no Solid Settings");''','''    if !dialog_open(h) {
        println!("  NO DIALOG; dispatched {:?}", h.state().dispatched.iter().rev().take(6).map(|i| i.id.clone()).collect::<Vec<_>>());
        for n in 1..=20 { frame(h); if dialog_open(h) { println!("  it came after {n} more frames"); break; } }
        println!("  painted {:?}", painted_texts(h));
    }
    assert!(dialog_open(h), "Cmd+Y opened no Solid Settings");''',1)
open(p,'w',encoding='utf-8').write(s)
