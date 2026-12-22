package cz.voltkit.core;

import com.mojang.logging.LogUtils;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import org.slf4j.Logger;

/**
 * Voltkit Core: small, deliberate tweaks for the Voltkit modpack.
 *
 * <ul>
 *   <li>Keeps IndustrialCraft 2 (EU) separate from Forge Energy (FE). IC2 Refactored ships a
 *       hard-wired EU/FE bridge with no config switch; the mixins in
 *       {@code cz.voltkit.core.mixin.ic2} turn it off. IC2's dedicated AE2 integration stays.</li>
 *   <li>Instead, two selective converter blocks link EU and FE: EU to FE Converter and FE to EU
 *       Converter (LV, 1 EU = 4 FE; {@link cz.voltkit.core.converter.EnergyConverters}).</li>
 *   <li>Connects Logistics: Automation pipes with BuildCraft both ways: BuildCraft item pipes get an
 *       insert-only item handler ({@link cz.voltkit.core.compat.BuildCraftPipeItemBridge}) and
 *       Logistics pipes accept items from BuildCraft pipes and machines
 *       ({@code cz.voltkit.core.mixin.logistics.LogisticsPipeAcceptMixin}).</li>
 *   <li>With BuildCraft's FE conversion on (Voltkit Lite), wooden kinesis pipes also take FE
 *       ({@link cz.voltkit.core.compat.BuildCraftKinesisFeBridge}).</li>
 * </ul>
 */
@Mod(VoltkitCore.MOD_ID)
public final class VoltkitCore {
    public static final String MOD_ID = "voltkit";
    private static final Logger LOGGER = LogUtils.getLogger();

    public VoltkitCore(IEventBus modBus) {
        if (ModList.get().isLoaded("ic2")) {
            LOGGER.info("Voltkit Core: IC2 EU/FE bridge disabled (IC2 machines, cables and items no longer use FE); EU/FE converter blocks added.");
            // the converters use IC2's API, so the class is only referenced when IC2 is present
            cz.voltkit.core.converter.EnergyConverters.register(modBus);
        }
        if (ModList.get().isLoaded("logistics")) {
            LOGGER.info("Voltkit Core: Logistics pipes accept items from BuildCraft pipes and machines.");
        }
        if (ModList.get().isLoaded("buildcrafttransport")) {
            // the bridge class touches BuildCraft types, so it is only referenced when BuildCraft is present
            modBus.addListener(RegisterCapabilitiesEvent.class, event -> cz.voltkit.core.compat.BuildCraftPipeItemBridge.register(event));
            // registered before BuildCraft's own providers: on connected sides BuildCraft answers the FE query
            // itself (without taking power), and the first non-null provider wins
            modBus.addListener(net.neoforged.bus.api.EventPriority.HIGHEST, RegisterCapabilitiesEvent.class,
                    event -> cz.voltkit.core.compat.BuildCraftKinesisFeBridge.register(event));
        }
    }
}
