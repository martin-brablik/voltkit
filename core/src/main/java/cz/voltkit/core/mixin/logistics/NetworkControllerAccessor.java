package cz.voltkit.core.mixin.logistics;

import com.logistics.core.lib.network.Order;
import com.logistics.pipe.network.NetworkController;
import java.util.Map;
import java.util.UUID;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(value = NetworkController.class, remap = false)
public interface NetworkControllerAccessor {
    @Accessor("inTransitOrders")
    Map<UUID, Order> voltkit$getInTransitOrders();
}
