package cz.voltkit.core.mixin.buildcraftjade;

import buildcraft.api.v2.BuildCraftApi;
import buildcraft.api.v2.BuildCraftServices;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/** Labels BuildCraft's Jade energy group "FE" when BuildCraft displays FE (see BuildCraftJadeEnergyMixin). */
@Mixin(targets = "buildcraft.compat.jade.BuildCraftJadePlugin$MjStorageProvider", remap = false)
public abstract class BuildCraftJadeUnitMixin {
    @ModifyConstant(method = "getGroups", constant = @Constant(stringValue = "MJ"))
    private String voltkit$unit(String unit) {
        return BuildCraftApi.service(BuildCraftServices.ENERGY).displayForgeEnergy() ? "FE" : unit;
    }
}
