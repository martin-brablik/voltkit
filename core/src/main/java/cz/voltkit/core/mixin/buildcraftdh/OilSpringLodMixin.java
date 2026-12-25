package cz.voltkit.core.mixin.buildcraftdh;

import buildcraft.energy.generation.features.OilStructure;
import com.seibel.distanthorizons.api.DhApi;
import net.minecraft.world.level.WorldGenLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Distant Horizons' generation doesn't create block entities, so BuildCraft's oil spring puts its own one
 * straight into the real level. The real chunk doesn't exist there yet, so the server thread had to
 * generate it and the game stood still for seconds (BuildCraft CE 8.0.31, Distant Horizons 3.3.3).
 * On DH threads the spring block is still placed; its block entity and first tick are not needed in LODs.
 */
@Mixin(value = OilStructure.Spring.class, remap = false)
public abstract class OilSpringLodMixin {
    @Inject(method = "generate(Lnet/minecraft/world/level/WorldGenLevel;I)V", cancellable = true,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/WorldGenLevel;getBlockEntity(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/level/block/entity/BlockEntity;"))
    private void voltkit$skipBlockEntityForLods(WorldGenLevel level, int totalSources, CallbackInfo ci) {
        if (DhApi.isDhThread()) {
            ci.cancel();
        }
    }
}
