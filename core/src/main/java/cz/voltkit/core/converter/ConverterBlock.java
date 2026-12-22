package cz.voltkit.core.converter;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/** One of the two EU/FE converter blocks (no facing: every side works). */
public class ConverterBlock extends Block implements EntityBlock {
    private final boolean euToFe;
    private final MapCodec<ConverterBlock> codec;

    public ConverterBlock(Properties properties, boolean euToFe) {
        super(properties);
        this.euToFe = euToFe;
        this.codec = simpleCodec(p -> new ConverterBlock(p, euToFe));
    }

    @Override
    protected MapCodec<? extends Block> codec() {
        return codec;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return euToFe ? new EuToFeConverterBlockEntity(pos, state) : new FeToEuConverterBlockEntity(pos, state);
    }

    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide) {
            return null;
        }
        return (lvl, pos, st, be) -> {
            if (be instanceof ConverterBlockEntity converter) {
                converter.serverTick();
            }
        };
    }
}
