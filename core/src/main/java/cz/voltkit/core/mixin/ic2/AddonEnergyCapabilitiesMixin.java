package cz.voltkit.core.mixin.ic2;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** IC2 addon blocks (Advanced Solar Panels, ...) keep EU only, without an extra FE capability. */
@Mixin(targets = "ic2.api.registry.AddonEnergyCapabilities", remap = false)
public abstract class AddonEnergyCapabilitiesMixin {
    @Inject(method = "registerEnergyStorage", at = @At("HEAD"), cancellable = true, require = 1)
    private static void voltkit$noFe(CallbackInfo ci) {
        ci.cancel();
    }
}
