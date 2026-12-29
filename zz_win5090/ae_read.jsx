// AE_DIR: the folder with the exported movies and PNGs. Each into a comp of its own, its sixth frame to <name>.ae.png; what AE says of it to ae.txt.
(function () {
    var dir = $.global.AE_DIR, said = [], all = new Folder(dir).getFiles(), names = [], i;
    for (i = 0; i < all.length; i++) { var n = decodeURI(all[i].name); if (/\.mov$/.test(n) || /^png-\w+_0005\.png$/.test(n)) { names.push(n); } }
    names.sort(); app.newProject(); app.project.bitsPerChannel = 16;
    for (i = 0; i < names.length; i++) { try {
        var f = app.project.importFile(new ImportOptions(new File(dir + "/" + names[i]))), s = f.mainSource, guess = s.hasAlpha ? String(s.alphaMode) : "none";
        if (s.hasAlpha) { s.alphaMode = /premultiplied/.test(names[i]) ? AlphaMode.PREMULTIPLIED : AlphaMode.STRAIGHT; }
        var c = app.project.items.addComp(names[i], f.width, f.height, 1, 1, 25); c.layers.add(f);
        c.saveFrameToPng(5 / 25, new File(dir + "/" + names[i].replace(/\.\w+$/, "") + ".ae.png")); $.sleep(400);
        said.push([names[i], f.width + "x" + f.height, f.frameRate + " fps", f.duration + " s", "sound " + f.hasAudio, "alpha " + s.hasAlpha + " " + guess].join(", "));
    } catch (e) { said.push(names[i] + " FAILED: " + e.toString()); } }
    $.sleep(3000); var t = new File(dir + "/ae.txt"); t.encoding = "UTF-8"; t.open("w"); t.write(said.join("\n")); t.close();
    app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES); app.newProject();
    if ($.global.AE_QUIT) { app.exitAfterLaunchAndEval = true; app.quit(); }
    return said.join("\n");
})();
