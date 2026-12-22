package cz.voltkit.core.compat;

import buildcraft.api.v2.BuildCraftApi;
import buildcraft.api.v2.BuildCraftServices;
import buildcraft.lib.internal.mj.IMjReceiver;
import buildcraft.lib.internal.mj.MjCapabilities;
import buildcraft.lib.internal.mj.MjReceiverEnergyStorage;
import buildcraft.transport.internal.pipe.IPipeHolder;
import buildcraft.transport.internal.pipe.PipeFlow;
import com.mojang.logging.LogUtils;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.ICapabilityProvider;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.energy.IEnergyStorage;
import org.slf4j.Logger;

/**
 * With BuildCraft's automatic FE conversion on (Voltkit Lite: {@code powerMode=DISPLAY_FE}), BuildCraft
 * machines accept FE and kinesis pipes deliver into FE blocks - but kinesis pipes themselves only take
 * power from engines (MJ). This gives the receiving side of a kinesis pipe (the wooden kinesis pipe, the
 * same pipe that takes power from engines) BuildCraft's own FE-to-MJ adapter, so FE generators and other
 * mods' cables can feed a kinesis network too. Other kinesis pipes stay as they are (BuildCraft's rule:
 * power enters through wooden pipes). With the conversion off (Standard: {@code MJ_ONLY}) nothing changes.
 */
public final class BuildCraftKinesisFeBridge {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final ResourceLocation PIPE_HOLDER =
            ResourceLocation.fromNamespaceAndPath("buildcrafttransport", "entity_pipe_holder");

    private BuildCraftKinesisFeBridge() {
    }

    public static void register(RegisterCapabilitiesEvent event) {
        BlockEntityType<?> type = BuiltInRegistries.BLOCK_ENTITY_TYPE.get(PIPE_HOLDER);
        if (type == null) {
            LOGGER.warn("Voltkit Core: BuildCraft pipe holder {} not found, kinesis FE input not registered.", PIPE_HOLDER);
            return;
        }
        registerFor(event, type);
        LOGGER.info("Voltkit Core: wooden kinesis pipes accept FE when BuildCraft's FE conversion is on.");
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void registerFor(RegisterCapabilitiesEvent event, BlockEntityType type) {
        ICapabilityProvider<BlockEntity, Direction, IEnergyStorage> provider = (be, side) -> {
            if (side == null || !conversionOn()) {
                return null;
            }
            // Ask the pipe flow itself: the holder only answers on sides that are already connected, and
            // another mod's cable checks for a capability before the kinesis pipe has connected to it.
            // Only kinesis sections that take power (wooden kinesis pipes) expose an MJ receiver.
            if (!(be instanceof IPipeHolder holder) || holder.getPipe() == null) {
                return null;
            }
            PipeFlow flow = holder.getPipe().getFlow();
            IMjReceiver receiver = flow == null ? null : flow.getCapability(MjCapabilities.CAP_RECEIVER, side);
            return receiver == null ? null : new MjReceiverEnergyStorage(receiver);
        };
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, type, (ICapabilityProvider) provider);
    }

    private static boolean conversionOn() {
        try {
            return BuildCraftApi.service(BuildCraftServices.ENERGY).automaticFeConversionEnabled();
        } catch (RuntimeException e) {
            return false; // energy service not ready yet
        }
    }
}
