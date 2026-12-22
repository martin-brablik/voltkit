package cz.voltkit.core.mixin.ic2;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** IC2 cables no longer push EU into FE or Mekanism machines next to them. */
@Mixin(targets = "ic2.forge.Ic2ForgeEnergyBridge", remap = false)
public abstract class Ic2ForgeEnergyBridgeMixin {
    @Inject(method = "registerSink", at = @At("HEAD"), cancellable = true, require = 1)
    private static void voltkit$noSink(Level level, BlockPos pos, CallbackInfo ci) {
        ci.cancel();
    }

    @Inject(method = "queuePosition", at = @At("HEAD"), cancellable = true, require = 1)
    private static void voltkit$noQueue(Level level, BlockPos pos, CallbackInfo ci) {
        ci.cancel();
    }
}
