package cz.voltkit.core.mixin.ic2;

import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.capabilities.BlockCapability;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.ICapabilityProvider;
import net.neoforged.neoforge.capabilities.ItemCapability;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** IC2 block entities and electric items no longer expose an FE energy capability. */
@Mixin(targets = "ic2.forge.Ic2Capabilities", remap = false)
public abstract class Ic2CapabilitiesMixin {
    @SuppressWarnings({"rawtypes", "unchecked"})
    @Redirect(method = "register", require = 1, at = @At(value = "INVOKE",
            target = "Lnet/neoforged/neoforge/capabilities/RegisterCapabilitiesEvent;registerBlockEntity(Lnet/neoforged/neoforge/capabilities/BlockCapability;Lnet/minecraft/world/level/block/entity/BlockEntityType;Lnet/neoforged/neoforge/capabilities/ICapabilityProvider;)V"))
    private static void voltkit$skipFeBlockCapability(RegisterCapabilitiesEvent event, BlockCapability capability,
                                                          BlockEntityType type, ICapabilityProvider provider) {
        if (capability == Capabilities.EnergyStorage.BLOCK) {
            return;
        }
        event.registerBlockEntity(capability, type, provider);
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    @Redirect(method = "register", require = 1, at = @At(value = "INVOKE",
            target = "Lnet/neoforged/neoforge/capabilities/RegisterCapabilitiesEvent;registerItem(Lnet/neoforged/neoforge/capabilities/ItemCapability;Lnet/neoforged/neoforge/capabilities/ICapabilityProvider;[Lnet/minecraft/world/level/ItemLike;)V"))
    private static void voltkit$skipFeItemCapability(RegisterCapabilitiesEvent event, ItemCapability capability,
                                                         ICapabilityProvider provider, ItemLike[] items) {
        if (capability == Capabilities.EnergyStorage.ITEM) {
            return;
        }
        event.registerItem(capability, provider, items);
    }
}
