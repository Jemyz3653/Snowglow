package studio.detemkur.snowglow;

import java.util.ArrayList;
import java.util.List;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.sounds.BlockSoundSet;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.PushReaction;
import org.slf4j.LoggerFactory;
import static studio.detemkur.snowglow.DecorationBlock.Style.*;

public final class Snowglow implements ModInitializer {
    public static final String MOD_ID = "snowglow";
    private static final List<Item> DECORATIONS = new ArrayList<>();

    @Override public void onInitialize() {
        Item icon = register("present_cranberry", GIFT, BlockSoundSets.WOOD, 0, true);
        register("present_pine", GIFT, BlockSoundSets.WOOD, 0, true);
        register("present_midnight", GIFT, BlockSoundSets.WOOD, 0, true);
        register("present_plum", GIFT, BlockSoundSets.WOOD, 0, true);
        register("pine_wreath", WREATH, BlockSoundSets.GRASS, 0, false);
        register("stocking", STOCKING, BlockSoundSets.WOOL, 0, false);
        register("pine_garland", GARLAND, BlockSoundSets.GRASS, 0, false);
        register("fairy_garland", GARLAND, BlockSoundSets.GRASS, 10, false);
        register("holiday_candles", CANDLES, BlockSoundSets.CANDLE, 11, false);
        register("bauble_cranberry", BAUBLE, BlockSoundSets.GLASS, 0, false);
        register("bauble_gold", BAUBLE, BlockSoundSets.GLASS, 0, false);
        register("bauble_ice", BAUBLE, BlockSoundSets.GLASS, 0, false);
        register("bauble_plum", BAUBLE, BlockSoundSets.GLASS, 0, false);
        register("tree_star", STAR, BlockSoundSets.METAL, 12, false);
        register("yard_snowman", SNOWMAN, BlockSoundSets.SNOW, 0, true);
        register("candy_cane", CANDY_CANE, BlockSoundSets.WOOD, 0, false);
        register("winter_lantern", LANTERN, BlockSoundSets.LANTERN, 14, true);
        register("ice_lantern", ICE_LANTERN, BlockSoundSets.GLASS, 12, true);
        ResourceKey<CreativeModeTab> tab = ResourceKey.create(Registries.CREATIVE_MODE_TAB, id("decorations"));
        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, tab, FabricCreativeModeTab.builder()
            .title(Component.translatable("itemGroup.snowglow.decorations"))
            .icon(() -> new ItemStack(icon))
            .build());
        CreativeModeTabEvents.modifyOutputEvent(tab).register(output -> DECORATIONS.forEach(output::accept));
        LoggerFactory.getLogger(MOD_ID).info("Snowglow registered {} holiday decorations", DECORATIONS.size());
    }

    private static Item register(String name, DecorationBlock.Style style, ResourceKey<BlockSoundSet> sound,
                                 int light, boolean collides) {
        Identifier id = id(name);
        ResourceKey<Block> blockKey = ResourceKey.create(Registries.BLOCK, id);
        BlockBehaviour.Properties properties = BlockBehaviour.Properties.of().setId(blockKey)
            .strength(0.35F).sound(sound).noOcclusion().pushReaction(PushReaction.POPPED);
        if (!collides) properties.noCollision();
        if (light > 0) properties.lightLevel(state -> state.getValue(LightDecorationBlock.LIT) ? light : 0);
        Block block = light > 0 ? new LightDecorationBlock(style, properties) : new DecorationBlock(style, properties);
        Registry.register(BuiltInRegistries.BLOCK, blockKey, block);
        ResourceKey<Item> itemKey = ResourceKey.create(Registries.ITEM, id);
        Item item = Registry.register(BuiltInRegistries.ITEM, itemKey,
            new BlockItem(block, new Item.Properties().setId(itemKey).useBlockDescriptionPrefix()));
        DECORATIONS.add(item);
        return item;
    }

    static Identifier id(String path) { return Identifier.fromNamespaceAndPath(MOD_ID, path); }
}
