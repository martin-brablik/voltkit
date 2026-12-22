package cz.voltkit.core.mixin.ic2;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** IC2 no longer talks to Mekanism's energy API directly. */
@Mixin(targets = "ic2.forge.MekanismEnergyCompat", remap = false)
public abstract class MekanismEnergyCompatMixin {
    @Inject(method = "isAvailable", at = @At("HEAD"), cancellable = true, require = 1)
    private static void voltkit$unavailable(CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false);
    }
}
