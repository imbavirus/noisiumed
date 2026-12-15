package za.co.infernos.noisiumed.mixin;

import com.google.common.collect.ImmutableMap;
import za.co.infernos.noisiumed.compat.lithium.NoisiumLithiumCompat;
import za.co.infernos.noisiumed.util.ModUtil;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Supplier;

public class NoisiumMixinPlugin implements IMixinConfigPlugin {
	// C2ME OpenCL overwrites doFill at priority 1100. Both variants redirect inside it.
	private static final Map<String, Supplier<Boolean>> GENERATOR_VARIANTS = ImmutableMap.of(
			"za.co.infernos.noisiumed.mixin.NoiseChunkGeneratorMixin", () -> !NoisiumLithiumCompat.isLithiumLoaded(),
			"za.co.infernos.noisiumed.mixin.compat.lithium.LithiumNoiseChunkGeneratorMixin", NoisiumLithiumCompat::isLithiumLoaded
	);

	@Override
	public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
		Supplier<Boolean> generatorVariant = GENERATOR_VARIANTS.get(mixinClassName);
		return generatorVariant == null || (generatorVariant.get()
				&& !ModUtil.isModPresent("c2me_opts_accel_opencl")
				&& !ModUtil.isModPresent("c2me-opts-accel-opencl"));
	}

	@Override
	public void onLoad(String mixinPackage) {}

	@Override
	public String getRefMapperConfig() {
		return "noisiumed-common.refmap.json";
	}

	@Override
	public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {}

	@Override
	public List<String> getMixins() {
		return null;
	}

	@Override
	public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {}

	@Override
	public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {}
}
