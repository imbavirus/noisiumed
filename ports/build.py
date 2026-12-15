import sys, re, json, shutil, subprocess as sp, pathlib as pl, os

P = pl.Path
v, l = sys.argv[1:]
if v not in "1.21.8 1.21.10 1.21.11 26.1.2 26.2 26.3 26.4".split() or l not in (
    "fabric",
    "neoforge",
):
    raise ValueError("Unsupported target")
if v not in ("26.1.2", "26.2") and (v, l) != ("1.21.11", "fabric"):
    raise ValueError("Use v3.1.0 for targets without the OpenCL add-on")
base = P(v)
old = v.startswith("1.")
fab = l == "fabric"
src = base / l / "src"
out = base / l / "out"
if out.exists():
    shutil.rmtree(out)
for p in (src, out):
    p.mkdir(exist_ok=True, parents=True)
java = P(os.environ["JAVA_21_HOME" if old else "JAVA_25_HOME"]) / "bin"


def mapping(path):
    c = {}
    m = {}
    for line in path.read_text().splitlines()[1:]:
        a = line.split("\t")
        if a[0] == "c":
            owner = a[1]
            c[owner] = a[2]
        elif a[1] in ("f", "m"):
            m[owner, a[3], a[2]] = a[4]
    return c, m


def translate(s):
    mc, mm = mapping(base / "moj.tiny")
    fc, fm = mapping(base / "inter.tiny")
    names = {}

    def desc(d):
        return re.sub("L([^;]+);", lambda m: "L" + mc.get(m[1], m[1]) + ";", d)

    for key in [
        "NoiseSettings",
        "MaterialRuleList",
        "NoiseChunk",
        "NoiseChunk$BlockStateFiller",
        "DensityFunction",
        "DensityFunction$FunctionContext",
        "ChunkAccess",
        "LevelChunkSection",
        "BlockState",
        "Holder",
        "Biome",
        "BiomeResolver",
        "Climate",
        "Climate$Sampler",
        "PalettedContainerRO",
        "PalettedContainer",
        "Blender",
        "StructureManager",
        "RandomState",
        "NoiseBasedChunkGenerator",
        "LevelHeightAccessor",
        "BlockBehaviour$BlockStateBase",
        "FluidState",
    ]:
        k = next(
            x for x in mc if x.endswith("/" + key) and x.startswith("net/minecraft/")
        )
        val = fc[mc[k]]
        s = s.replace("L" + k + ";", "L" + val + ";")
        names[key.replace("$", ".")] = val.replace("/", ".").replace("$", ".")
        for (o, n, d), b in mm.items():
            if (
                o != k
                or n
                not in "getCellWidth getCellHeight materialRuleList calculate set states biomes nonEmptyBlockCount tickingBlockCount tickingFluidCount fillBiomesFromNoise recreate getAndSetUnchecked getNoiseBiome isAir isRandomlyTicking getFluidState isEmpty doFill setBlockState lambda$fillFromNoise$11 getSectionIndex getSections acquire release recalcBlockCounts".split()
            ):
                continue
            if n == "set" and d != "(ILjava/lang/Object;)V":
                continue
            if n == "setBlockState" and ";Z)" not in d:
                continue
            if n == "getNoiseBiome" and key != "BiomeResolver":
                continue
            if n in ("getSectionIndex", "getSections") and key not in (
                "LevelHeightAccessor",
                "ChunkAccess",
            ):
                continue
            if (
                n in ("acquire", "release", "getAndSetUnchecked", "recreate")
                and key
                != dict(
                    acquire="LevelChunkSection",
                    release="LevelChunkSection",
                    getAndSetUnchecked="PalettedContainer",
                    recreate="PalettedContainerRO",
                )[n]
            ):
                continue
            if n in ("isRandomlyTicking", "isAir") and (
                key != "BlockBehaviour$BlockStateBase" or d != "()Z"
            ):
                continue
            if n == "biomes" and key != "LevelChunkSection":
                continue
            names[n] = fm.get((mc[k], b, desc(d)), b)
    s = re.sub("^import net.minecraft.*$", "", s, flags=re.M)
    (base / "names.json").write_text(json.dumps(names, indent=2))
    return re.sub(
        r"\b("
        + "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
        + r")\b",
        lambda m: names[m[0]],
        s,
    )


s = (
    P("Port.java.in")
    .read_text()
    .replace(
        "import org.spongepowered.asm.mixin.*;",
        "import za.co.infernos.noisiumed.FastSection;\nimport org.spongepowered.asm.mixin.*;",
    )
)
mixins = ["Shape", "Chain", "PaletteWriter", "Section", "Generator"]
if v in ("26.3", "26.4"):
    # The material rule chain and cell size fields were removed in 26.3.
    s = s.replace(
        "import net.minecraft.world.level.levelgen.material.MaterialRuleList;", ""
    )
    s = s[: s.index("@Mixin(NoiseSettings")] + s[s.index("@Mixin(PalettedContainer") :]
    s = s.replace("Climate.Sampler sampler, ", "").replace("z+dz,sampler", "z+dz")
    s = (
        s[: s.index("    @Shadow protected abstract ChunkAccess")]
        + s[s.index("    @Redirect") :]
    )
    s = (
        s[: s.index("    @Overwrite private ChunkAccess")]
        + """
    @Redirect(method="lambda$buildTerrain$0", at=@At(value="INVOKE",target="Lnet/minecraft/world/level/chunk/LevelChunkSection;release()V"))
    private void noisium$finish(LevelChunkSection section) {
        try {
            if (FastSection.RECOUNT) section.recalcBlockCounts();
        } finally {
            section.release();
        }
    }
}
"""
    )
    mixins = mixins[2:]
    if v == "26.4":
        # The biome palette now has 16 samples per axis. Respect custom fillSection implementations.
        s = (
            s[: s.index("    @Overwrite public void fillBiomes")]
            + s[s.index("    @Override public void noisium$write") :]
        )
        s = (
            s.replace("NoiseBasedChunkGenerator.class", "ChunkTerrainBuilder.class")
            .replace('method="doFill"', 'method="setBlock"')
            .replace(
                "private BlockState noisium$place",
                "private static BlockState noisium$place",
            )
            .replace('method="lambda$buildTerrain$0"', 'method="fillChunk"')
        )
        s = s.replace(
            "        ((FastSection)",
            "        if (!FastSection.RECOUNT && !section.getBlockState(x,y,z).isAir()) return section.setBlockState(x,y,z,state,lock);\n        ((FastSection)",
        )
        s += """
@Mixin(BiomeResolver.class)
interface BiomeFill {
    @Shadow Holder<Biome> getBiome(int x,int y,int z);

    @Overwrite default PalettedContainer<Holder<Biome>> fillSection(PalettedContainerRO<Holder<Biome>> existing,int x,int y,int z) {
        var palette = existing.recreate();
        var writer = (PaletteWriter)(Object)palette;
        int index = 0;
        for (int dy=0;dy<16;dy++)
            for (int dz=0;dz<16;dz++)
                for (int dx=0;dx<16;dx++)
                    writer.noisium$setIndex(index++,getBiome(x+dx,y+dy,z+dz));
        return palette;
    }
}
"""
        mixins.append("BiomeFill")
if old:
    s = s.replace("lambda$fillFromNoise$0", "lambda$fillFromNoise$11")
else:
    s = s.replace("/*FLUID_FIELD*/", "@Shadow private short fluidCount;").replace(
        "/*FLUID_COUNT*/", "fluidCount++; if (fluid.isRandomlyTicking())"
    )
entry = """package za.co.infernos.noisiumed;
import net.minecraft.world.level.block.state.BlockState;
public interface FastSection {
    boolean RECOUNT = Entry.present("lithium") || Entry.present("canary") || Entry.present("radium");
    void noisium$write(int x,int y,int z,BlockState value);
}"""
if old and fab:
    s = translate(s)
    entry = translate(entry)
(src / "Port.java").write_text(s)
(src / "FastSection.java").write_text(entry)
code = "package za.co.infernos.noisiumed;\n"
if fab:
    code += """import net.fabricmc.loader.api.FabricLoader;
public class Entry implements net.fabricmc.api.ModInitializer {
    static boolean present(String id) {return FabricLoader.getInstance().isModLoaded(id);}
    public void onInitialize() {"""
    (out / "fabric.mod.json").write_text(
        json.dumps(
            dict(
                schemaVersion=1,
                id="noisiumed",
                name="Noisiumed",
                version="3.1.1+mc" + v,
                license="LGPL-3.0-only",
                authors=["Infernos"],
                icon="icon.png",
                breaks={"biox": "*", "connector": "*"},
                suggests={"c2me": "*"},
                contact={"sources": "https://github.com/imbavirus/noisiumed"},
                environment="*",
                entrypoints={"main": ["za.co.infernos.noisiumed.Entry"]},
                mixins=["noisiumed.mixins.json"],
                depends=dict(minecraft="=" + v, fabricloader=">=0.20.1"),
            )
        )
    )
else:
    code += """@net.neoforged.fml.common.Mod("noisiumed")
public class Entry {
    static boolean present(String id) {return net.neoforged.fml.ModList.get().isLoaded(id);}
    public Entry() {"""
    (out / "META-INF").mkdir()
    (out / "META-INF/neoforge.mods.toml").write_text(f"""modLoader="javafml"
loaderVersion="[1,)"
license="LGPL-3.0-only"
[[mods]]
modId="noisiumed"
version="3.1.1"
displayName="Noisiumed"
authors="Infernos"
logoFile="icon.png"
description="Optimises world generation."
[[mixins]]
config="noisiumed.mixins.json"
[[dependencies.noisiumed]]
modId="minecraft"
type="required"
versionRange="[{v}]"
ordering="NONE"
side="BOTH"
[[dependencies.noisiumed]]
modId="biox"
type="incompatible"
ordering="NONE"
side="BOTH"
[[dependencies.noisiumed]]
modId="neoforge"
type="required"
versionRange="[{next((base / "neo/libraries/net/neoforged/neoforge").iterdir()).name},)"
ordering="NONE"
side="BOTH"
""")
(src / "Entry.java").write_text(
    code
    + """
        org.slf4j.LoggerFactory.getLogger("noisiumed").info("Loading Noisiumed. Section recount: {}", FastSection.RECOUNT);
    }
}"""
)
(out / "noisiumed.mixins.json").write_text(
    json.dumps(
        {
            "required": True,
            "minVersion": "0.8",
            "package": "za.co.infernos.noisiumed.mixin",
            "compatibilityLevel": "JAVA_21",
            "mixins": mixins,
            "injectors": {"defaultRequire": 1},
        }
    )
)
lookup = (
    "net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded(id)"
    if fab
    else "net.neoforged.fml.loading.LoadingModList.get().getModFileById(id) != null"
)
(src / "Guard.java").write_text(
    P("Guard.java.in").read_text().replace("LOOKUP", lookup)
)
config = out / "noisiumed.mixins.json"
config.write_text(
    json.dumps(
        dict(json.loads(config.read_text()), plugin="za.co.infernos.noisiumed.Guard")
    )
)
libs = list((base / "fabric-control/libraries").rglob("*.jar"))
if not fab:
    libs = (
        list((base / "neo/libraries").rglob("sponge-mixin-*.jar"))
        + libs
        + list((base / "neo/libraries").rglob("loader-*.jar"))
    )
game = (
    next((base / "fabric-control/.fabric").rglob("server-intermediary.jar"))
    if old and fab
    else base / ("named.jar" if old else "server-" + v + ".jar")
)
cp = ":".join(map(str, [game, *libs, *base.glob("slf4j-api*.jar")]))
sp.run(
    [java / "javac", "-proc:none", "-cp", cp, "-d", out, *src.glob("*.java")],
    check=True,
)
shutil.copy("../LICENSE", out)
shutil.copy("../fabric/src/main/resources/assets/noisium/icon.png", out)
sp.run(
    [java / "jar", "cf", base / f"noisiumed-{l}-3.1.1+mc{v}.jar", "-C", out, "."],
    check=True,
)
