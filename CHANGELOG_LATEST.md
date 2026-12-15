## v3.0.7 • Minecraft 1.21.1

Fixed a startup crash with C2ME's OpenCL acceleration addon on NeoForge and Fabric ([issue #8](https://github.com/imbavirus/noisiumed/issues/8)). This affects players and servers with or without Lithium.

When the addon is installed, Noisiumed leaves the noise generator to C2ME. This also skips Noisiumed's generator optimization if you disable acceleration in the addon's config. Other Noisiumed optimizations remain available. If you use C2ME without the OpenCL addon, the generator optimization stays enabled.

Choose the jar for your loader. The tested C2ME OpenCL builds require Java 25. No OpenCL addon is required to use Noisiumed.

### Verification

Dedicated servers generated and saved new chunks before and after restart on NeoForge 21.1.249 with C2ME OpenCL 0.4.0-alpha.0.120 and Fabric Loader 0.19.3 with C2ME OpenCL 0.4.0-alpha.0.30. OpenCL ran on a PoCL CPU device with fallback disabled. GPU execution was not verified. A test-only LWJGL device enumeration adapter was used on Linux and is absent from both jars.
