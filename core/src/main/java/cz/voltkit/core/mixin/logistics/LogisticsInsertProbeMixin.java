package cz.voltkit.core.mixin.logistics;

import com.logistics.core.lib.storage.IItemKey;
import com.logistics.core.lib.storage.IItemStorage;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Logistics' NeoForge item storage caps a requested insert at Integer.MAX_VALUE items but returns
 * {@code maxAmount - leftover} from the uncapped amount. The Supplier module asks for its free room
 * with {@code insert(item, Long.MAX_VALUE, simulate)}, so it always saw ~9.2e18 free slots: it kept
 * ordering into a full machine, the refused items went to the default route and their orders were
 * placed again (Logistics 0.8.13, still in 0.9.0-rc.1). Larger requests are answered from the capped
 * amount here, so the Supplier waits until there is room.
 */
@Mixin(targets = "com.logistics.neoforge.storage.NeoForgeItemStorage", remap = false)
public abstract class LogisticsInsertProbeMixin {
    @Inject(method = "insert(Lcom/logistics/core/lib/storage/IItemKey;JZ)J", at = @At("HEAD"), cancellable = true)
    private void voltkit$capInsertRequest(IItemKey item, long maxAmount, boolean simulate,
                                          CallbackInfoReturnable<Long> cir) {
        if (maxAmount > Integer.MAX_VALUE) {
            cir.setReturnValue(((IItemStorage) this).insert(item, Integer.MAX_VALUE, simulate));
        }
    }
}
