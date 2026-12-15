import json, os, hashlib, zipfile, subprocess as sp, concurrent.futures as cf, pathlib as pl

P = pl.Path


def get(url, p):
    if not P(p).exists():
        sp.run(
            ["curl", "-fsSL", "--retry", "3", url, "-o", str(p) + ".part"], check=True
        )
        os.replace(str(p) + ".part", p)


get("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json", "mc")


def prep(v):
    p = P(v)
    p.mkdir(exist_ok=True)
    get(
        next(i["url"] for i in json.load(open("mc"))["versions"] if i["id"] == v),
        p / "v.json",
    )
    d = json.load(open(p / "v.json"))["downloads"]
    for k in ("server", "server_mappings"):
        if k in d:
            t = p / ("server.jar" if k == "server" else "moj.txt")
            get(d[k]["url"], t)
            assert hashlib.sha1(t.read_bytes()).hexdigest() == d[k]["sha1"]
    with zipfile.ZipFile(p / "server.jar") as z:
        for f in z.namelist():
            if f.endswith(".jar"):
                (p / f.split("/")[-1]).write_bytes(z.read(f))
    get(
        "https://meta.fabricmc.net/v2/versions/loader/"
        + v
        + "/0.20.1/1.1.2/server/jar",
        p / "fabric.jar",
    )
    if v.startswith("1."):
        get(
            f"https://maven.fabricmc.net/net/fabricmc/intermediary/{v}/intermediary-{v}-v2.jar",
            p / "inter.jar",
        )
        (p / "inter.tiny").write_bytes(
            zipfile.ZipFile(p / "inter.jar").read("mappings/mappings.tiny")
        )
    print("ready", v, flush=True)


list(
    cf.ThreadPoolExecutor(4).map(
        prep, "1.21.11 26.2 26.1.2 26.3 1.21.10 1.21.8 26.4".split()
    )
)
