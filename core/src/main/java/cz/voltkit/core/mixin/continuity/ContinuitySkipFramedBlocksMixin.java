package cz.voltkit.core.mixin.continuity;

import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.ModelResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Continuity decides whether to wrap a model by asking it for its quads while the models are still
 * being baked. FramedBlocks models are not ready for that: double blocks (double slope, divided
 * slope, ...) look up their two halves in the block renderer at that moment, get null and cache it
 * for good. Every later render then throws, which in JEI means stutter, garbage drawn over the screen
 * and invisible items (FramedBlocks 10.6.3 + Continuity 3.0.12).
 *
 * <p>FramedBlocks does its own connected textures for camouflaged blocks, so Continuity has nothing
 * to add there; its models are simply left unwrapped.
 */
@Mixin(targets = "me.pepperbell.continuity.client.model.bakedmodel.ModelWrappingHandler", remap = false)
public abstract class ContinuitySkipFramedBlocksMixin {
    @Inject(method = "wrap(Lnet/minecraft/client/resources/model/BakedModel;Lnet/minecraft/client/resources/model/ModelResourceLocation;)Lnet/minecraft/client/resources/model/BakedModel;",
            at = @At("HEAD"), cancellable = true)
    private void voltkit$leaveFramedBlocksUnwrapped(BakedModel model, ModelResourceLocation location,
                                                     CallbackInfoReturnable<BakedModel> cir) {
        if (model != null && model.getClass().getName().startsWith("xfacthd.framedblocks.")) {
            cir.setReturnValue(model);
        }
    }
}
