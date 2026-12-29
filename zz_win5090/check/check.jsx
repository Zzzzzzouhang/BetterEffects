// Exported ProRes movies in a real Premiere: one step for each. (ExtendScript; run by the runner of bridges/pr/check.)
(function (g) {
    "use strict";
    var TICKS = 254016000000, json = g.BAEPremiere.json, OUT = g.BAECheckRoot + "/results", MOVIES = g.BAECheckRoot + "/../movies";
    function say(e) { return String(e.message || e) + (e.line ? " (line " + e.line + ")" : ""); }
    function attempt(f) { try { return f(); } catch (e) { return {error: say(e)}; } }
    function onDisk(path) { return new File(path).fsName; }
    function same(a, b) { function plain(p) { return String(p).replace(/^\\\\\?\\/, "").replace(/\\/g, "/").toLowerCase(); } return plain(a) === plain(b); }
    function project() {
        var file = onDisk(OUT + "/prores.prproj"), k;
        if (app.project && same(app.project.path, file)) { return; }
        app.newProject(file);
        for (k = 0; k < 50 && !same(app.project.path, file); k += 1) { $.sleep(200); }
        if (!same(app.project.path, file)) { throw new Error("no new project; open now: " + app.project.path); }
    }
    function item(name) {
        var all = app.project.rootItem.children, i;
        for (i = 0; i < all.numItems; i += 1) { if (all[i].name === name) { return all[i]; } }
        return null;
    }
    function look(name) {
        project();
        var file = onDisk(MOVIES + "/" + name), out = {}, one, how, s, k, q, base = onDisk(OUT + "/frames/" + name.replace(/\.\w+$/, "")), tries = [base, base + ".png"];
        new Folder(OUT + "/frames").create();
        out.imported = String(app.project.importFiles([file], true, app.project.rootItem, false));
        for (k = 0; k < 50 && !item(name); k += 1) { $.sleep(200); }
        one = item(name); if (!one) { throw new Error("not imported"); }
        out.offline = attempt(function () { return one.isOffline(); });
        out.interpretation = attempt(function () {
            how = one.getFootageInterpretation(); var said = {rate: how.frameRate, aspect: how.pixelAspectRatio, alpha: how.alphaUsage, field: how.fieldType, ignore: how.ignoreAlpha};
            if (/4444/.test(name) || /straight/.test(name)) { how.alphaUsage = /premultiplied/.test(name) ? 2 : 1; how.ignoreAlpha = false; said.set = String(one.setFootageInterpretation(how)); said.now = one.getFootageInterpretation().alphaUsage; }
            return said;
        });
        out.columns = attempt(function () { return String(one.getProjectColumnsMetadata()).slice(0, 1500); });
        s = app.project.createNewSequenceFromClips(name, [one], app.project.rootItem) || app.project.activeSequence;
        for (k = 0; k < 50 && !s; k += 1) { $.sleep(200); s = app.project.activeSequence; }
        app.project.activeSequence = s; app.enableQE();
        out.size = [s.frameSizeHorizontal, s.frameSizeVertical]; out.frame = String(s.timebase); out.video = s.videoTracks[0].clips.numItems; out.audio = s.audioTracks.numTracks ? s.audioTracks[0].clips.numItems : 0;
        out.length = attempt(function () { return Number(s.videoTracks[0].clips[0].end.ticks) / TICKS; });
        s.setPlayerPosition(String(Math.round(0.2 * TICKS))); $.sleep(300);
        q = qe.project.getActiveSequence(); q.exportFramePNG(q.CTI.timecode, base);
        for (k = 0; k < 60 && !new File(tries[0]).exists && !new File(tries[1]).exists; k += 1) { $.sleep(100); }
        if (!new File(tries[1]).exists && new File(tries[0]).exists) { new File(tries[0]).rename(name.replace(/\.\w+$/, "") + ".png"); }
        out.shot = new File(tries[1]).exists;
        app.project.save();
        return out;
    }
    var names = [], all = new Folder(MOVIES).getFiles(), i;
    for (i = 0; i < all.length; i += 1) { if (/\.mov$/.test(all[i].name) || /^png-\w+_0005\.png$/.test(all[i].name)) { names.push(decodeURI(all[i].name)); } }
    names.sort();
    g.BAECheck = {
        steps: function () { var out = [], k; for (k = 0; k < names.length; k += 1) { out.push({name: names[k].replace(/\.\w+$/, ""), needs: null, minutes: 2}); } return json(out); },
        run: function (step) {
            var started = new Date().getTime(), out = {step: step}, k, name;
            for (k = 0; k < names.length; k += 1) { if (names[k].replace(/\.\w+$/, "") === step) { name = names[k]; } }
            try { out.result = look(name); } catch (e) { out.error = say(e); }
            out.seconds = (new Date().getTime() - started) / 1000;
            return json(out);
        }
    };
}($.global));
