"""Extension panels made for the window tests, and what is to be seen of them. For Windows and for a Mac."""

import os

MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<ExtensionManifest Version="7.0" ExtensionBundleId="org.bae.cover" ExtensionBundleVersion="1.0.0">
  <ExtensionList>{list}</ExtensionList>
  <ExecutionEnvironment>
    <HostList><Host Name="AEFT" Version="[16.0,99.9]"/></HostList><LocaleList><Locale Code="All"/></LocaleList>
    <RequiredRuntimeList><RequiredRuntime Name="CSXS" Version="9.0"/></RequiredRuntimeList>
  </ExecutionEnvironment>
  <DispatchInfoList>{info}</DispatchInfoList>
</ExtensionManifest>"""
INFO = """<Extension Id="org.bae.cover.{name}"><DispatchInfo>
  <Resources><MainPath>./{name}.html</MainPath></Resources><Lifecycle><AutoVisible>true</AutoVisible></Lifecycle>
  <UI><Type>Panel</Type><Menu>Cover {name}</Menu><Geometry><Size><Height>{side}</Height><Width>{side}</Width></Size></Geometry></UI>
</DispatchInfo></Extension>"""
# A page of one colour with a field. It says how often it was pressed, and what is in the field.
FIELD = """<!doctype html><meta charset="utf-8"><style>html, body {{ margin: 0; height: 100%; background: rgb{color}; }}
input {{ position: absolute; left: 20px; top: 20px; width: 120px; height: 24px; border: 0; outline: 0; background: #fff; caret-color: transparent; }}</style>
<input id="i" spellcheck="false" autocomplete="off"><script>var n = 0, i = document.getElementById("i"), file = {file};
function say() {{ cep.fs.writeFile(file, n + "|" + i.value); }} say(); i.addEventListener("input", say);
addEventListener("mousedown", function () {{ n++; say(); }});</script>"""


def make(home, colors, page, side):
    """Puts the extension into BAE's folder for them: a panel for each of `colors`. The folder it is in, where each
    page writes `<name>.txt`."""
    folder = os.path.join(home, "data", "CEP", "extensions", "org.bae.cover")
    os.makedirs(os.path.join(folder, "CSXS"))
    with open(os.path.join(folder, "CSXS", "manifest.xml"), "w", encoding="utf-8") as file:
        file.write(MANIFEST.format(list="".join(f'<Extension Id="org.bae.cover.{n}" Version="1.0.0"/>' for n in colors),
                                   info="".join(INFO.format(name=n, side=side) for n in colors)))
    for name, color in colors.items():
        with open(os.path.join(folder, f"{name}.html"), "w", encoding="utf-8") as file:
            file.write(page.format(color=color, file=repr(os.path.join(folder, name + ".txt"))))
    return folder


def where(picture, color):
    """The box around the pixels of `color` in `picture` (left, top, right, bottom), and how many there are."""
    from PIL import ImageChops

    is_it = [channel.point(lambda v, w=w: 255 if v == w else 0) for channel, w in zip(picture.split(), color)]
    both = ImageChops.multiply(ImageChops.multiply(is_it[0], is_it[1]), is_it[2])
    return both.getbbox(), both.histogram()[255]


def changed(before, now, box):
    """The part of `box` that is another picture now: a rectangle, how many pixels of it, and of how many."""
    from PIL import ImageChops

    # (A page's very edge is mixed with what is beside it.)
    box = (box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2)
    other = ImageChops.difference(before.crop(box), now.crop(box)).convert("L").point(lambda v: 255 if v else 0)
    at = other.getbbox()
    return at, other.histogram()[255], (box[2] - box[0]) * (box[3] - box[1])
