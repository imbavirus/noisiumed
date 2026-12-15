# Noisiumed 3.1.2 for Quilt

These files are for Quilt Loader 0.30.2. Choose the matching Minecraft version and install only one Noisiumed jar. For Fabric and NeoForge use [3.1.1](https://github.com/imbavirus/noisiumed/releases/tag/v3.1.1) where available or [3.1.0](https://github.com/imbavirus/noisiumed/releases/tag/v3.1.0) otherwise.

The Quilt build uses Quilt’s Fabric compatibility layer with a dedicated loader requirement. Its classes match the corresponding Fabric release. The 1.21.11, 26.1.2 and 26.2 builds include the OpenCL add-on exclusion.

Each released jar was checked on a dedicated Quilt server. Four new Overworld chunks matched the same-loader control for block states, biomes, heightmaps and structures before and after restart. No client, OpenCL execution, modpack or speed claims.

From ports/ run python3 quilt.py with the corresponding Fabric release jar as its only argument. Use version 3.1.1 for 1.21.11, 26.1.2 and 26.2. For the other Quilt targets build the Fabric input from tag v3.1.0.

# Noisiumed 3.1.1

Noisiumed 3.1.1 includes the generator exclusion from 3.0.7 for the standalone C2ME OpenCL add-on. When the add-on is installed, Noisiumed leaves generator placement and section locking to C2ME. The other optimizations remain active.

This update covers Fabric 1.21.11 and both Fabric and NeoForge for 26.1.2 and 26.2. For all other new targets use [3.1.0](https://github.com/imbavirus/noisiumed/releases/tag/v3.1.0).

All five builds passed new generation, save, restart and four-chunk parity checks on dedicated servers without the add-on. OpenCL execution and modpack compatibility were not tested on these versions.

## Base port from 3.1.0


These standalone builds use the 1.21.6 stable optimizations, Mojang server names and Fabric Intermediary. The root Gradle modules remain the 1.21.6 baseline. The new build is in this directory.

Use a clean Linux build directory, Python 3.10+, curl and JDKs 21 and 25. Set JAVA_21_HOME and JAVA_25_HOME. From ports/ run bash prepare.sh to fetch the official server bundles, mappings and NeoForge installers. For each target create a separate fabric-control directory inside its version directory, copy its fabric.jar and server.jar there and start the unmodified Fabric dedicated server once with the relevant Java version under the Minecraft EULA. Stop it cleanly. This provides Fabric libraries and the remapped 1.21.x server jar. Never use a production world. Run python3 build.py 1.21.11 fabric or substitute a supported version and loader. Output is inside the version directory.

Fabric Loader 0.20.1 and NeoForge builds pinned in neo.sh cover 1.21.8, 1.21.10, 1.21.11, 26.1.2, 26.2, 26.3 and 26.4. Java 21 applies to 1.21.x and Java 25 to 26.x. NeoForge for 26.4 is beta.

Port.java.in contains the shared mixins. The build selects the correct fluid counters, section locking and biome APIs for each game version. From 26.3 onward the old cell size getters and MaterialRuleList no longer exist. The 26.4 terrain builder already locks the section array and supports biome resolver overrides. The port preserves those changes.

Dedicated-server checks compared four full Overworld chunks at chunk coordinates 512–513 on both axes, seed 642018, against the same loader without the mod. Saved block states, biomes, heightmaps and structures matched before and after restart. This is a limited correctness check. No speedup, client or third-party compatibility result is implied.


