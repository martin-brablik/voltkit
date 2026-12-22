package cz.voltkit.core.converter;

import cz.voltkit.core.VoltkitCore;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The two selective EU/FE converters (Voltkit Standard and Expanded): EU to FE Converter and FE to EU
 * Converter, LV (32 EU/t), 1 EU = 4 FE. IC2's own automatic EU/FE bridge stays off (mixins in
 * {@code cz.voltkit.core.mixin.ic2}); these blocks are the only way between the two systems.
 * Registered only when IC2 is present: this class and the block entities use IC2's API.
 */
public final class EnergyConverters {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(VoltkitCore.MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(VoltkitCore.MOD_ID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, VoltkitCore.MOD_ID);

    public static final DeferredBlock<ConverterBlock> EU_TO_FE = BLOCKS.register("eu_to_fe_converter",
            () -> new ConverterBlock(properties(), true));
    public static final DeferredBlock<ConverterBlock> FE_TO_EU = BLOCKS.register("fe_to_eu_converter",
            () -> new ConverterBlock(properties(), false));

    public static final DeferredItem<BlockItem> EU_TO_FE_ITEM = ITEMS.register("eu_to_fe_converter",
            () -> new ConverterItem(EU_TO_FE.get()));
    public static final DeferredItem<BlockItem> FE_TO_EU_ITEM = ITEMS.register("fe_to_eu_converter",
            () -> new ConverterItem(FE_TO_EU.get()));

    @SuppressWarnings("DataFlowIssue")
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<EuToFeConverterBlockEntity>> EU_TO_FE_ENTITY =
            BLOCK_ENTITIES.register("eu_to_fe_converter",
                    () -> BlockEntityType.Builder.of(EuToFeConverterBlockEntity::new, EU_TO_FE.get()).build(null));
    @SuppressWarnings("DataFlowIssue")
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<FeToEuConverterBlockEntity>> FE_TO_EU_ENTITY =
            BLOCK_ENTITIES.register("fe_to_eu_converter",
                    () -> BlockEntityType.Builder.of(FeToEuConverterBlockEntity::new, FE_TO_EU.get()).build(null));

    /** IC2's "Generators And Wiring" tab, next to its transformers and storage blocks. */
    private static final ResourceKey<CreativeModeTab> IC2_WIRING_TAB =
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.fromNamespaceAndPath("ic2", "generators_and_wiring"));

    private static final ResourceKey<CreativeModeTab> FUNCTIONAL_TAB =
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, ResourceLocation.withDefaultNamespace("functional_blocks"));

    private EnergyConverters() {
    }

    private static Block.Properties properties() {
        return Block.Properties.of().mapColor(MapColor.METAL).strength(3.0F, 6.0F)
                .requiresCorrectToolForDrops().sound(SoundType.METAL);
    }

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        BLOCK_ENTITIES.register(modBus);
        modBus.addListener(RegisterCapabilitiesEvent.class, EnergyConverters::registerCapabilities);
        modBus.addListener(BuildCreativeModeTabContentsEvent.class, EnergyConverters::addToCreativeTab);
    }

    private static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, EU_TO_FE_ENTITY.get(), (be, side) -> be.energyStorage());
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, FE_TO_EU_ENTITY.get(), (be, side) -> be.energyStorage());
    }

    private static void addToCreativeTab(BuildCreativeModeTabContentsEvent event) {
        boolean ic2Tab = BuiltInRegistries.CREATIVE_MODE_TAB.containsKey(IC2_WIRING_TAB.location());
        if (event.getTabKey().equals(ic2Tab ? IC2_WIRING_TAB : FUNCTIONAL_TAB)) {
            event.accept(EU_TO_FE_ITEM.get());
            event.accept(FE_TO_EU_ITEM.get());
        }
    }

    /** Block item with a short description of rate and voltage. */
    private static final class ConverterItem extends BlockItem {
        ConverterItem(Block block) {
            super(block, new Item.Properties());
        }

        @Override
        public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
            String key = getDescriptionId() + ".tooltip";
            tooltip.add(Component.translatable(key).withStyle(ChatFormatting.GRAY));
            tooltip.add(Component.translatable("block.voltkit.converter.tooltip.rate").withStyle(ChatFormatting.GRAY));
        }
    }
}
