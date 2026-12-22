package cz.voltkit.core.converter;

import ic2.api.energy.tile.IEnergyEmitter;
import ic2.api.energy.tile.IEnergySink;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.energy.IEnergyStorage;

/**
 * EU to FE Converter: takes EU from IC2 cables and machines (LV, up to 32 EU/t; higher voltage
 * makes IC2 explode it like any LV machine) and gives out up to 128 FE/t: pushed into FE blocks
 * next to it and extractable through its FE capability.
 */
public class EuToFeConverterBlockEntity extends ConverterBlockEntity implements IEnergySink {
    private static final int FE_PER_TICK = EU_PER_TICK * FE_PER_EU;

    /** FE that may still leave this tick (pushed or extracted). */
    private int feBudget = FE_PER_TICK;

    private final IEnergyStorage storage = new IEnergyStorage() {
        @Override
        public int receiveEnergy(int toReceive, boolean simulate) {
            return 0;
        }

        @Override
        public int extractEnergy(int toExtract, boolean simulate) {
            int fe = Math.max(0, Math.min(toExtract, Math.min(feBudget, storedFe())));
            if (!simulate && fe > 0) {
                eu -= (double) fe / FE_PER_EU;
                feBudget -= fe;
                setChanged();
            }
            return fe;
        }

        @Override
        public int getEnergyStored() {
            return storedFe();
        }

        @Override
        public int getMaxEnergyStored() {
            return (int) (BUFFER_EU * FE_PER_EU);
        }

        @Override
        public boolean canExtract() {
            return true;
        }

        @Override
        public boolean canReceive() {
            return false;
        }
    };

    public EuToFeConverterBlockEntity(BlockPos pos, BlockState state) {
        super(EnergyConverters.EU_TO_FE_ENTITY.get(), pos, state);
    }

    @Override
    public IEnergyStorage energyStorage() {
        return storage;
    }

    @Override
    protected void tickEnergy() {
        feBudget = FE_PER_TICK;
        for (Direction side : Direction.values()) {
            if (feBudget <= 0 || storedFe() <= 0) {
                break;
            }
            BlockPos target = worldPosition.relative(side);
            BlockEntity neighbour = level.getBlockEntity(target);
            if (neighbour instanceof ConverterBlockEntity) {
                continue; // never straight back into the other converter
            }
            IEnergyStorage fe = level.getCapability(Capabilities.EnergyStorage.BLOCK, target, side.getOpposite());
            if (fe != null && fe.canReceive()) {
                int sent = fe.receiveEnergy(Math.min(feBudget, storedFe()), false);
                if (sent > 0) {
                    eu -= (double) sent / FE_PER_EU;
                    feBudget -= sent;
                    setChanged();
                }
            }
        }
    }

    // IC2 side

    @Override
    public boolean acceptsEnergyFrom(IEnergyEmitter emitter, Direction side) {
        return !(emitter instanceof ConverterBlockEntity);
    }

    @Override
    public double getDemandedEnergy() {
        return Math.max(0, BUFFER_EU - eu);
    }

    @Override
    public int getSinkTier() {
        return TIER;
    }

    @Override
    public double injectEnergy(Direction side, double amount, double voltage) {
        double accepted = Math.max(0, Math.min(amount, BUFFER_EU - eu));
        eu += accepted;
        if (accepted > 0) {
            setChanged();
        }
        return amount - accepted;
    }
}
