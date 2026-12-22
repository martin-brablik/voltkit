package cz.voltkit.core.mixin.ic2;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.capabilities.BlockCapability;
import net.neoforged.neoforge.capabilities.Capabilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * IC2 cables no longer visually connect to FE blocks. AE2 blocks are kept, because IC2's
 * own AE2 integration (EU into AE2 networks) is a deliberate, selective compat.
 */
@Mixin(targets = "ic2.core.block.wiring.AbstractCableBlock", remap = false)
public abstract class AbstractCableBlockMixin {
    @SuppressWarnings({"rawtypes", "unchecked"})
    @Redirect(method = "isEuConnectable(Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;Lnet/minecraft/core/Direction;)Z",
            require = 1, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/Level;getCapability(Lnet/neoforged/neoforge/capabilities/BlockCapability;Lnet/minecraft/core/BlockPos;Ljava/lang/Object;)Ljava/lang/Object;"))
    private static Object voltkit$noFeNeighbour(Level level, BlockCapability capability, BlockPos pos, Object context) {
        if (capability == Capabilities.EnergyStorage.BLOCK
                && !"ae2".equals(BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()).getNamespace())) {
            return null;
        }
        return level.getCapability(capability, pos, context);
    }
}
