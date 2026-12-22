package cz.voltkit.core.mixin.ic2;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** IC2 chargers and batteries no longer charge or drain FE items. */
@Mixin(targets = "ic2.forge.ForgeEnergyItemManager", remap = false)
public abstract class ForgeEnergyItemManagerMixin {
    @Inject(method = "init", at = @At("HEAD"), cancellable = true, require = 1)
    private static void voltkit$doNotRegister(CallbackInfo ci) {
        ci.cancel();
    }
}
