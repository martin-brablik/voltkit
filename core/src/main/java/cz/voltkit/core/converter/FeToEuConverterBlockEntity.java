package cz.voltkit.core.converter;

import ic2.api.energy.tile.IEnergyAcceptor;
import ic2.api.energy.tile.IEnergySource;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.energy.IEnergyStorage;

/**
 * FE to EU Converter: takes FE from any side (FE cables, Mekanism, BuildCraft's FE engines...) and
 * emits it into IC2 cables and machines as LV EU, up to 32 EU/t.
 */
public class FeToEuConverterBlockEntity extends ConverterBlockEntity implements IEnergySource {
    private final IEnergyStorage storage = new IEnergyStorage() {
        @Override
        public int receiveEnergy(int toReceive, boolean simulate) {
            int fe = Math.max(0, Math.min(toReceive, (int) Math.floor((BUFFER_EU - eu) * FE_PER_EU)));
            if (!simulate && fe > 0) {
                eu += (double) fe / FE_PER_EU;
                setChanged();
            }
            return fe;
        }

        @Override
        public int extractEnergy(int toExtract, boolean simulate) {
            return 0;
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
            return false;
        }

        @Override
        public boolean canReceive() {
            return true;
        }
    };

    public FeToEuConverterBlockEntity(BlockPos pos, BlockState state) {
        super(EnergyConverters.FE_TO_EU_ENTITY.get(), pos, state);
    }

    @Override
    public IEnergyStorage energyStorage() {
        return storage;
    }

    // IC2 side

    @Override
    public boolean emitsEnergyTo(IEnergyAcceptor receiver, Direction side) {
        return !(receiver instanceof ConverterBlockEntity);
    }

    @Override
    public double getOfferedEnergy() {
        return Math.min(eu, EU_PER_TICK);
    }

    @Override
    public void drawEnergy(double amount) {
        eu = Math.max(0, eu - amount);
        setChanged();
    }

    @Override
    public int getSourceTier() {
        return TIER;
    }
}
