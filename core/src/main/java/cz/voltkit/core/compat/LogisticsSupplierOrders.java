package cz.voltkit.core.compat;

import java.util.Collections;
import java.util.Set;
import java.util.UUID;
import java.util.WeakHashMap;

/**
 * Ids of the orders Logistics Suppliers placed. Weak keys: an id is forgotten once the network
 * controller no longer holds the order, so nothing piles up. Server thread only.
 */
public final class LogisticsSupplierOrders {
    private static final Set<UUID> IDS = Collections.newSetFromMap(new WeakHashMap<>());

    private LogisticsSupplierOrders() {
    }

    public static void add(UUID id) {
        if (id != null) {
            IDS.add(id);
        }
    }

    public static boolean contains(UUID id) {
        return id != null && IDS.contains(id);
    }
}
