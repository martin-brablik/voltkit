package cz.voltkit.core.compat;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.Level;

/** Recognises BuildCraft blocks by registry namespace, so it needs no BuildCraft classes at runtime. */
public final class BuildCraftNeighbours {
    private BuildCraftNeighbours() {
    }

    /** True for BuildCraft pipes and machines (all buildcraft* mods) and Additional Pipes. */
    public static boolean isBuildCraftBlock(Level level, BlockPos pos) {
        if (level == null || !level.isLoaded(pos)) {
            return false;
        }
        String namespace = BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()).getNamespace();
        return namespace.startsWith("buildcraft") || namespace.equals("additionalpipes");
    }
}
