package cz.voltkit.core.converter;

import ic2.api.energy.EnergyNet;
import ic2.api.energy.tile.IEnergyTile;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.energy.IEnergyStorage;

/**
 * Shared part of the two EU/FE converters: a small internal buffer kept in EU, joining and leaving
 * IC2's energy net, saving the buffer. Rate and tier are fixed: LV (tier 1, 32 EU/t), 1 EU = 4 FE.
 */
public abstract class ConverterBlockEntity extends BlockEntity implements IEnergyTile {
    public static final int FE_PER_EU = 4;
    public static final int EU_PER_TICK = 32;
    public static final int TIER = 1;
    public static final double BUFFER_EU = 1024;

    protected double eu;
    private boolean inEnergyNet;

    protected ConverterBlockEntity(BlockEntityType<?> type, BlockPos pos, BlockState state) {
        super(type, pos, state);
    }

    /** FE side of the converter (capability for all sides). */
    public abstract IEnergyStorage energyStorage();

    public void serverTick() {
        // joined on the first tick, not in onLoad: the chunk must be in the level for IC2's net
        if (!inEnergyNet) {
            EnergyNet.instance.addBlockEntityTile(this);
            inEnergyNet = true;
        }
        tickEnergy();
    }

    protected void tickEnergy() {
    }

    private void leaveEnergyNet() {
        if (inEnergyNet && level != null && !level.isClientSide) {
            EnergyNet.instance.removeTile(this);
        }
        inEnergyNet = false;
    }

    @Override
    public void setRemoved() {
        leaveEnergyNet();
        super.setRemoved();
    }

    @Override
    public void onChunkUnloaded() {
        leaveEnergyNet();
        super.onChunkUnloaded();
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        eu = Math.max(0, Math.min(BUFFER_EU, tag.getDouble("eu")));
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        tag.putDouble("eu", eu);
    }

    protected int storedFe() {
        return (int) Math.floor(eu * FE_PER_EU);
    }
}
