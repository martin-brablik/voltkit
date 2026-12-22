package cz.voltkit.core.compat;

import buildcraft.transport.internal.IInjectable;
import buildcraft.transport.internal.pipe.PipeApi;
import com.mojang.logging.LogUtils;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.ICapabilityProvider;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.items.IItemHandler;
import org.slf4j.Logger;

/**
 * BuildCraft item pipes only expose BuildCraft's own injection API, so pipes from other mods
 * (Logistics: Automation) could not deliver into them. This gives BuildCraft pipe holders a
 * standard insert-only item handler that forwards to that API. Fluid and kinesis pipes get none, and
 * BuildCraft's pipe-to-pipe connection rules are untouched (it checks those before inventories).
 * BuildCraft only injects on sides where the pipe is connected; it connects to a Logistics pipe
 * because {@code LogisticsPipeAcceptMixin} lets that pipe show its item handler to BuildCraft.
 */
public final class BuildCraftPipeItemBridge {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final ResourceLocation PIPE_HOLDER =
            ResourceLocation.fromNamespaceAndPath("buildcrafttransport", "entity_pipe_holder");

    private BuildCraftPipeItemBridge() {
    }

    public static void register(RegisterCapabilitiesEvent event) {
        BlockEntityType<?> type = BuiltInRegistries.BLOCK_ENTITY_TYPE.get(PIPE_HOLDER);
        if (type == null) {
            LOGGER.warn("Voltkit Core: BuildCraft pipe holder {} not found, pipe item bridge not registered.", PIPE_HOLDER);
            return;
        }
        registerFor(event, type);
        LOGGER.info("Voltkit Core: BuildCraft item pipes accept items from other mods' pipes.");
    }

    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void registerFor(RegisterCapabilitiesEvent event, BlockEntityType type) {
        ICapabilityProvider<BlockEntity, Direction, IItemHandler> provider = (be, side) -> {
            if (side == null || injectable(be, side) == null) {
                return null; // not an item pipe on this side (fluid/kinesis pipe, plug, ...)
            }
            return new InsertOnly(be, side);
        };
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, type, (ICapabilityProvider) provider);
    }

    private static IInjectable injectable(BlockEntity be, Direction side) {
        Level level = be.getLevel();
        return level == null ? null : level.getCapability(PipeApi.CAP_INJECTABLE, be.getBlockPos(), side);
    }

    private record InsertOnly(BlockEntity be, Direction side) implements IItemHandler {
        @Override
        public int getSlots() {
            return 1;
        }

        @Override
        public ItemStack getStackInSlot(int slot) {
            return ItemStack.EMPTY;
        }

        @Override
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            if (stack.isEmpty()) {
                return stack;
            }
            Level level = be.getLevel();
            if (level == null || level.isClientSide()) {
                return stack;
            }
            IInjectable target = injectable(be, side);
            if (target == null || !target.canInjectItems(side)) {
                return stack;
            }
            // BuildCraft raises a speed below 0.01 to its default, so 0 means "normal pipe speed"
            ItemStack left = target.injectItem(stack.copy(), !simulate, side, null, 0.0);
            return left == null ? ItemStack.EMPTY : left;
        }

        @Override
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            return ItemStack.EMPTY;
        }

        @Override
        public int getSlotLimit(int slot) {
            return 64;
        }

        @Override
        public boolean isItemValid(int slot, ItemStack stack) {
            return true;
        }
    }
}
