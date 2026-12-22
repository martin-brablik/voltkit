package cz.voltkit.core.mixin.ic2;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.capabilities.BlockCapability;
import net.neoforged.neoforge.capabilities.Capabilities;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** The IC2 Teleporter only draws from adjacent IC2 (EU) storage, not from FE storage. */
@Mixin(targets = "ic2.core.block.machine.tileentity.TileEntityTeleporter", remap = false)
public abstract class TileEntityTeleporterMixin {
    @SuppressWarnings({"rawtypes", "unchecked"})
    @Redirect(method = {"getAvailableEnergy", "consumeEnergy"}, require = 2, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/Level;getCapability(Lnet/neoforged/neoforge/capabilities/BlockCapability;Lnet/minecraft/core/BlockPos;Ljava/lang/Object;)Ljava/lang/Object;"))
    private Object voltkit$noFeStorage(Level level, BlockCapability capability, BlockPos pos, Object context) {
        if (capability == Capabilities.EnergyStorage.BLOCK) {
            return null;
        }
        return level.getCapability(capability, pos, context);
    }
}
