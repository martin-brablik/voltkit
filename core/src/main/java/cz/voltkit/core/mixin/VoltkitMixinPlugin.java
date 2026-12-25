package cz.voltkit.core.mixin;

import java.util.List;
import java.util.Set;
import net.neoforged.fml.loading.LoadingModList;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/** Applies the IC2 / Logistics / Continuity / BuildCraft / BuildCraft-Jade / Distant Horizons mixins only when those mods are installed (editions differ). */
public final class VoltkitMixinPlugin implements IMixinConfigPlugin {
    private boolean ic2Present;
    private boolean logisticsPresent;
    private boolean continuityPresent;
    private boolean buildcraftJadePresent;
    private boolean buildcraftPresent;
    private boolean distantHorizonsPresent;

    @Override
    public void onLoad(String mixinPackage) {
        ic2Present = LoadingModList.get().getModFileById("ic2") != null;
        logisticsPresent = LoadingModList.get().getModFileById("logistics") != null;
        continuityPresent = LoadingModList.get().getModFileById("continuity") != null;
        buildcraftPresent = LoadingModList.get().getModFileById("buildcraftlib") != null;
        distantHorizonsPresent = LoadingModList.get().getModFileById("distanthorizons") != null;
        buildcraftJadePresent = LoadingModList.get().getModFileById("buildcraftlib") != null
                && LoadingModList.get().getModFileById("jade") != null;
    }

    @Override
    public String getRefMapperConfig() {
        return null;
    }

    @Override
    public boolean shouldApplyMixin(String targetClassName, String mixinClassName) {
        if (mixinClassName.contains(".ic2.")) {
            return ic2Present;
        }
        if (mixinClassName.contains(".logistics.")) {
            return logisticsPresent;
        }
        if (mixinClassName.contains(".continuity.")) {
            return continuityPresent;
        }
        if (mixinClassName.contains(".buildcraftjade.")) {
            return buildcraftJadePresent;
        }
        if (mixinClassName.contains(".buildcraft.")) {
            return buildcraftPresent;
        }
        if (mixinClassName.contains(".distanthorizons.")) {
            return distantHorizonsPresent;
        }
        if (mixinClassName.contains(".buildcraftdh.")) {
            return buildcraftPresent && distantHorizonsPresent;
        }
        return true;
    }

    @Override
    public void acceptTargets(Set<String> myTargets, Set<String> otherTargets) {
    }

    @Override
    public List<String> getMixins() {
        return null;
    }

    @Override
    public void preApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }

    @Override
    public void postApply(String targetClassName, ClassNode targetClass, String mixinClassName, IMixinInfo mixinInfo) {
    }
}
