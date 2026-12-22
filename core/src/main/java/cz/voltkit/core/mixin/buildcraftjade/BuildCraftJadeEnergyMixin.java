package cz.voltkit.core.mixin.buildcraftjade;

import buildcraft.api.v2.BuildCraftApi;
import buildcraft.api.v2.BuildCraftServices;
import buildcraft.api.v2.energy.EnergyService;
import net.minecraft.nbt.CompoundTag;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * BuildCraft's Jade plugin always reports machine energy in MJ, even with BuildCraft set to show FE
 * (Voltkit Lite: {@code powerMode=DISPLAY_FE}). When BuildCraft displays FE, the energy entry is
 * written in whole FE instead; {@link BuildCraftJadeUnitMixin} relabels the group. MJ_ONLY is untouched.
 */
@Mixin(targets = "buildcraft.compat.jade.BuildCraftJadePlugin", remap = false)
public abstract class BuildCraftJadeEnergyMixin {
    @Shadow
    private static CompoundTag energyTag(long current, long capacity, long divisor) {
        throw new AssertionError();
    }

    @Inject(method = "mjEnergyTag", at = @At("HEAD"), cancellable = true)
    private static void voltkit$feEnergyTag(long microCurrent, long microCapacity, CallbackInfoReturnable<CompoundTag> cir) {
        EnergyService energy = BuildCraftApi.service(BuildCraftServices.ENERGY);
        if (!energy.displayForgeEnergy()) {
            return;
        }
        long fe = energy.conversion().microMjToWholeFe(Math.max(0, microCurrent));
        long feCapacity = energy.conversion().microMjToWholeFe(Math.max(0, microCapacity));
        CompoundTag tag = energyTag(fe, feCapacity, 1);
        tag.putString("Unit", "FE");
        cir.setReturnValue(tag);
    }

    // machines (Quarry, pumps, ...) get their energy group from mjReadableGroups, which labels it "MJ" itself
    @ModifyConstant(method = "mjReadableGroups", constant = @Constant(stringValue = "MJ"))
    private static String voltkit$machineUnit(String unit) {
        return BuildCraftApi.service(BuildCraftServices.ENERGY).displayForgeEnergy() ? "FE" : unit;
    }
}
