package ru.mihadge.diversity_of_flowers_neo.item;

import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import ru.mihadge.diversity_of_flowers_neo.DiversityOfFlowersNeo;

public class ModNetherCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> NETHER_CREATIVE_MODE_TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, DiversityOfFlowersNeo.MODID);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> DIVERSITY_OF_FLOWERS_ITEMS_TAB =
            NETHER_CREATIVE_MODE_TABS.register("nether_diversity_of_flowers_neo", () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.diversity_of_flowers_neo_nether"))
                    .icon(() -> ModItems.SCARLET_KELM_ITEM.get().getDefaultInstance())
                    .displayItems((parameters, output) -> {

                        output.accept(ModItems.SCARLET_KELM_ITEM);

                    })
                    .build());

    public static void register(net.neoforged.bus.api.IEventBus eventBus) {
        NETHER_CREATIVE_MODE_TABS.register(eventBus);
    }
}
