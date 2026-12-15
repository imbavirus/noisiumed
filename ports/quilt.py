"""Package a verified 3.1.x Fabric jar for Quilt Loader's Fabric compatibility layer."""

import json, sys, zipfile, pathlib

src = pathlib.Path(sys.argv[1])
with zipfile.ZipFile(src) as z:
    mod = json.loads(z.read("fabric.mod.json"))
    v = mod["depends"]["minecraft"].lstrip("=")
    assert mod["id"] == "noisiumed" and v in (
        "1.21.11",
        "1.21.8",
        "1.21.10",
        "26.1.2",
        "26.2",
        "26.3",
    )
    expected = "3.1.1" if v in ("1.21.11", "26.1.2", "26.2") else "3.1.0"
    assert src.name == f"noisiumed-fabric-{expected}+mc{v}.jar"
    mod["version"] = "3.1.2+mc" + v
    mod["depends"].update(fabricloader=">=0.19.5", quilt_loader=">=0.30.2")
    with zipfile.ZipFile(
        f"noisiumed-quilt-3.1.2+mc{v}.jar", "w", compression=zipfile.ZIP_DEFLATED
    ) as target:
        for f in z.namelist():
            target.writestr(f, json.dumps(mod) if f == "fabric.mod.json" else z.read(f))
