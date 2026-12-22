package cz.voltkit.core.mixin.buildcraft;

import buildcraft.lib.client.model.ModelPluggableItem;
import java.util.List;
import net.minecraft.client.renderer.block.model.BakedQuad;
import org.objectweb.asm.Opcodes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * BuildCraft's item model for pipe plugs (Pipe Pulsar) builds its quads from BuildCraft's own model
 * holders the first time it is asked and keeps them for good. Something asks while the models are
 * still being baked (log: "Tried to use the model buildcraftsilicon:plugs/pulsar_static before it was
 * baked!"), the holders are still empty then, and the item stays invisible until the next F3+T
 * (BuildCraft CE 8.0.31). An empty result is not kept, so the next render builds the real quads.
 */
@Mixin(value = ModelPluggableItem.class, remap = false)
public abstract class ModelPluggableItemCacheMixin {
    @Shadow
    private volatile List<BakedQuad> quads;

    @Redirect(method = "getBakedQuads",
            at = @At(value = "FIELD", opcode = Opcodes.PUTFIELD,
                    target = "Lbuildcraft/lib/client/model/ModelPluggableItem;quads:Ljava/util/List;"))
    private void voltkit$keepOnlyBakedQuads(ModelPluggableItem self, List<BakedQuad> baked) {
        if (!baked.isEmpty()) {
            this.quads = baked;
        }
    }
}
