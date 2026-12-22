package cz.voltkit.core.mixin.logistics;

import com.logistics.core.lib.network.FulfillmentMode;
import com.logistics.core.lib.network.ILogisticsNetwork;
import com.logistics.core.lib.network.Order;
import com.logistics.core.lib.pipe.PipeContext;
import com.logistics.core.lib.storage.IItemKey;
import com.logistics.pipe.modules.SupplierModule;
import com.logistics.pipe.network.NetworkRegistry;
import com.logistics.pipe.network.PipeNetwork;
import com.logistics.pipe.network.SupplierModeConfig;
import cz.voltkit.core.compat.LogisticsSupplierOrders;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.LongSupplier;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * A Supplier probes the room for each configured item separately and subtracts only that item's
 * own orders. One empty machine slot therefore counted as room for every item: with copper, tin and
 * iron configured, each ordered a stack into the same slot, only one fit and the rest went to the
 * default route (Logistics 0.8.13). The room an item sees here also excludes the other items already
 * on their way to this Supplier (dispatched orders only: an order still waiting in the queue, e.g.
 * for an item the network does not have, must not block the others). The Supplier's orders are
 * remembered for {@link LogisticsSupplierRequeueMixin}.
 */
@Mixin(value = SupplierModule.class, remap = false)
public abstract class LogisticsSupplierRoomMixin {
    /** Items on their way to the Supplier being checked, per item (server thread only). */
    @Unique
    private static final Map<Item, Long> voltkit$inTransit = new HashMap<>();
    @Unique
    private static long voltkit$inTransitAll;
    /** The item whose request is being decided (set just before {@code requestAmount}). */
    @Unique
    private static Item voltkit$current;

    @Shadow
    static long requestAmount(SupplierModeConfig modeConfig, long targetAmount, long currentAmount,
                              long pendingAmount, LongSupplier availableSpace, LongSupplier networkAvailable) {
        throw new AssertionError();
    }

    @Inject(method = "checkAndSupply", at = @At("HEAD"))
    private void voltkit$collectInTransit(PipeContext ctx, CallbackInfo ci) {
        voltkit$inTransit.clear();
        voltkit$inTransitAll = 0;
        voltkit$current = null;
        PipeNetwork network = NetworkRegistry.getOrCreateNetwork(ctx.world(), ctx.pos());
        if (network == null) {
            return;
        }
        BlockPos pos = ctx.pos();
        for (Order order : ((NetworkControllerAccessor) ((PipeNetworkAccessor) network).voltkit$getController())
                .voltkit$getInTransitOrders().values()) {
            if (order.requester().equals(pos) && order.amount() > 0) {
                voltkit$inTransit.merge(order.item().toStack(1).getItem(), order.amount(), Long::sum);
                voltkit$inTransitAll += order.amount();
            }
        }
    }

    @Redirect(method = "checkAndSupply",
            at = @At(value = "INVOKE",
                    target = "Lcom/logistics/core/lib/network/ILogisticsNetwork;getOrderedAmountFor(Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/item/ItemStack;)J"))
    private long voltkit$noteItem(ILogisticsNetwork network, BlockPos requester, ItemStack stack) {
        voltkit$current = stack.getItem();
        return network.getOrderedAmountFor(requester, stack);
    }

    @Redirect(method = "checkAndSupply",
            at = @At(value = "INVOKE",
                    target = "Lcom/logistics/pipe/modules/SupplierModule;requestAmount(Lcom/logistics/pipe/network/SupplierModeConfig;JJJLjava/util/function/LongSupplier;Ljava/util/function/LongSupplier;)J"))
    private long voltkit$roomWithoutOthersInFlight(SupplierModeConfig modeConfig, long targetAmount, long currentAmount,
                                                   long pendingAmount, LongSupplier availableSpace,
                                                   LongSupplier networkAvailable) {
        long own = voltkit$current == null ? 0 : voltkit$inTransit.getOrDefault(voltkit$current, 0L);
        // Infinite subtracts this item's own orders itself; the threshold modes do not.
        long inFlight = modeConfig.isWindowBounded() ? voltkit$inTransitAll - own : voltkit$inTransitAll;
        LongSupplier room = () -> Math.max(0, availableSpace.getAsLong() - Math.max(0, inFlight));
        return requestAmount(modeConfig, targetAmount, currentAmount, pendingAmount, room, networkAvailable);
    }

    @Redirect(method = "checkAndSupply",
            at = @At(value = "INVOKE",
                    target = "Lcom/logistics/core/lib/network/ILogisticsNetwork;placeOrder(Lcom/logistics/core/lib/storage/IItemKey;JLnet/minecraft/core/BlockPos;Lcom/logistics/core/lib/network/FulfillmentMode;)Ljava/util/UUID;"))
    private UUID voltkit$rememberOrder(ILogisticsNetwork network, IItemKey item, long amount, BlockPos requester,
                                       FulfillmentMode mode) {
        UUID id = network.placeOrder(item, amount, requester, mode);
        LogisticsSupplierOrders.add(id);
        return id;
    }
}
