package cz.voltkit.core.mixin.distanthorizons;

import com.seibel.distanthorizons.api.DhApi;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Distant Horizons builds LODs only from blocks, so the villagers, animals and other entities stored in
 * structure templates are not created on its threads. Besides the wasted work, spawning them can ask
 * the real level for far chunks and block the server thread (see {@link CatLodStructureCheckMixin}).
 */
@Mixin(StructureTemplate.class)
public abstract class StructureTemplateLodEntitiesMixin {
    @Inject(method = "addEntitiesToWorld", at = @At("HEAD"), cancellable = true)
    private void voltkit$skipEntitiesForLods(ServerLevelAccessor level, BlockPos pos, StructurePlaceSettings settings,
                                             CallbackInfo ci) {
        if (DhApi.isDhThread()) {
            ci.cancel();
        }
    }
}
