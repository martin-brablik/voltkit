package cz.voltkit.core.mixin.logistics;

import com.logistics.core.lib.storage.IItemKey;
import com.logistics.pipe.network.NetworkController;
import cz.voltkit.core.compat.LogisticsSupplierOrders;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * A failed delivery (the requester's inventory refused the items, or the provider ran dry) places
 * the order again. For a Supplier that loops: the refused stack goes to the default route, the
 * replacement order ships another one into the same full machine, and so on, draining the provider
 * (Logistics 0.8.13). A Supplier re-checks its stock and room every cycle and orders what is missing
 * itself, so its failed deliveries are only settled (in-transit, pending and reservation released,
 * as for a delivery) and not placed again. Orders of other requesters are untouched.
 */
@Mixin(value = NetworkController.class, remap = false)
public abstract class LogisticsSupplierRequeueMixin {
    @Inject(method = "notifyDeliveryFailed(Ljava/util/UUID;Lnet/minecraft/core/BlockPos;Lcom/logistics/core/lib/storage/IItemKey;J)Ljava/util/UUID;",
            at = @At("HEAD"), cancellable = true)
    private void voltkit$settleSupplierFailure(UUID orderId, BlockPos requester, IItemKey item, long amount,
                                               CallbackInfoReturnable<UUID> cir) {
        if (LogisticsSupplierOrders.contains(orderId)) {
            ((NetworkController) (Object) this).notifyDelivery(orderId, requester, item, amount);
            cir.setReturnValue(null);
        }
    }
}
