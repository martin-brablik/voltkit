package cz.voltkit.core.mixin.distanthorizons;

import com.seibel.distanthorizons.api.DhApi;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.animal.Cat;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * A spawning cat looks for a witch hut around it (black cats) in the real level, not in the chunks
 * being generated. When Distant Horizons generates a far village or hut for its LODs, the real chunks
 * there don't exist yet, so the server thread had to generate them and the game stood still for
 * seconds (Distant Horizons 3.3.3). LODs show no entities, so the lookup is skipped on DH threads.
 */
@Mixin(Cat.class)
public abstract class CatLodStructureCheckMixin {
    @Redirect(method = "finalizeSpawn", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/level/StructureManager;getStructureWithPieceAt(Lnet/minecraft/core/BlockPos;Lnet/minecraft/tags/TagKey;)Lnet/minecraft/world/level/levelgen/structure/StructureStart;"))
    private StructureStart voltkit$skipLookupForLods(StructureManager structures, BlockPos pos, TagKey<Structure> tag) {
        return DhApi.isDhThread() ? StructureStart.INVALID_START : structures.getStructureWithPieceAt(pos, tag);
    }
}
