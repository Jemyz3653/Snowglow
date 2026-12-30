package studio.detemkur.snowglow;

import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ScheduledTickAccess;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

class DecorationBlock extends HorizontalDirectionalBlock {
    enum Style {
        GIFT(false, false, 2, 0, 3, 14, 11, 13),
        WREATH(true, false, 1, 2, 12, 15, 15, 16),
        STOCKING(true, false, 4, 2, 12, 13, 15, 16),
        GARLAND(true, true, 0, 7, 12, 16, 15, 16),
        BAUBLE(true, true, 4, 3, 9, 12, 15, 16),
        CANDLES(false, false, 2, 0, 4, 14, 10, 12),
        STAR(false, true, 1, 0, 6, 15, 16, 10),
        SNOWMAN(false, false, 2, 0, 2, 14, 16, 14),
        CANDY_CANE(false, false, 3, 0, 6, 13, 16, 10),
        LANTERN(false, false, 3, 0, 3, 13, 16, 13),
        ICE_LANTERN(false, false, 3, 0, 3, 13, 10, 13);

        final boolean wall;
        final boolean acceptsLeaves;
        final Map<Direction, VoxelShape> shapes;

        Style(boolean wall, boolean acceptsLeaves,
              int x0, int y0, int z0, int x1, int y1, int z1) {
            this.wall = wall;
            this.acceptsLeaves = acceptsLeaves;
            this.shapes = Shapes.rotateHorizontal(Block.box(x0, y0, z0, x1, y1, z1));
        }

    }


    protected final Style style;

    DecorationBlock(Style style, Properties properties) {
        super(properties);
        this.style = style;
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }


    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return style.shapes.get(state.getValue(FACING));
    }

    @Override public BlockState getStateForPlacement(BlockPlaceContext context) {
        if (style.wall && !context.getClickedFace().getAxis().isHorizontal()) return null;
        Direction facing = style.wall ? context.getClickedFace() : context.getHorizontalDirection().getOpposite();
        BlockState state = defaultBlockState().setValue(FACING, facing);
        return state.canSurvive(context.getLevel(), context.getClickedPos()) ? state : null;
    }

    private Direction supportDirection(BlockState state) {
        return style.wall ? state.getValue(FACING).getOpposite() : Direction.DOWN;
    }

    @Override protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        Direction towardSupport = supportDirection(state);
        BlockPos supportPos = pos.relative(towardSupport);
        if (style.acceptsLeaves && level.getBlockState(supportPos).is(BlockTags.LEAVES)) return true;
        return Block.canSupportCenter(level, supportPos, towardSupport.getOpposite());
    }

    @Override protected BlockState updateShape(BlockState state, LevelReader level, ScheduledTickAccess ticks,
                                              BlockPos pos, Direction direction, BlockPos neighborPos,
                                              BlockState neighbor, RandomSource random) {
        if (direction == supportDirection(state) && !state.canSurvive(level, pos)) return Blocks.AIR.defaultBlockState();
        return super.updateShape(state, level, ticks, pos, direction, neighborPos, neighbor, random);
    }
}
