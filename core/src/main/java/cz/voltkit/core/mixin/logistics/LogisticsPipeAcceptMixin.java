package cz.voltkit.core.mixin.logistics;

import com.logistics.core.lib.pipe.PipeContext;
import cz.voltkit.core.compat.BuildCraftNeighbours;
import net.minecraft.core.Direction;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Logistics pipes only take items from other Logistics pipes (or from a block one of their modules
 * explicitly allows, e.g. a crafting pipe's autocrafter), and they hide their item handler on every
 * other side. BuildCraft pipes and machines connect to a block only when it has an item handler, so
 * they never connected to a Logistics pipe: nothing could be piped in, and items the Logistics pipe
 * sent into the BuildCraft pipe were refused (BuildCraft only injects on connected sides) and dropped.
 *
 * <p>Here a BuildCraft (or Additional Pipes) neighbour counts like a Logistics pipe for that one
 * acceptance check. Routing, connections and module rules of Logistics are not touched.
 */
@Mixin(targets = {"com.logistics.pipe.ItemPipe", "com.logistics.pipe.ChassisPipe"}, remap = false)
public abstract class LogisticsPipeAcceptMixin {
    @Redirect(method = "canAcceptFrom(Lcom/logistics/core/lib/pipe/PipeContext;Lnet/minecraft/core/Direction;Lnet/minecraft/world/item/ItemStack;)Z",
            at = @At(value = "INVOKE",
                    target = "Lcom/logistics/core/lib/pipe/PipeContext;isNeighborPipe(Lnet/minecraft/core/Direction;)Z"))
    private boolean voltkit$buildCraftNeighbourCountsAsPipe(PipeContext context, Direction side) {
        return context.isNeighborPipe(side)
                || BuildCraftNeighbours.isBuildCraftBlock(context.world(), context.pos().relative(side));
    }
}
