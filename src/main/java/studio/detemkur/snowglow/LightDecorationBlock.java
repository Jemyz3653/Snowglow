package studio.detemkur.snowglow;

import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;

final class LightDecorationBlock extends DecorationBlock {
    static final BooleanProperty LIT = BlockStateProperties.LIT;

    LightDecorationBlock(Style style, Properties properties) {
        super(style, properties);
        registerDefaultState(defaultBlockState().setValue(LIT, true));
    }


    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        super.createBlockStateDefinition(builder);
        builder.add(LIT);
    }

    @Override protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                                         Player player, BlockHitResult hit) {
        if (!player.getMainHandItem().isEmpty() || !player.mayBuild()) return InteractionResult.PASS;
        if (!level.isClientSide()) {
            BlockState updated = state.cycle(LIT);
            level.setBlockAndUpdate(pos, updated);
            level.playSound(null, pos, SoundEvents.LEVER_CLICK, SoundSource.BLOCKS, 0.35F,
                updated.getValue(LIT) ? 1.15F : 0.85F);
        }
        return InteractionResult.SUCCESS;
    }
}
