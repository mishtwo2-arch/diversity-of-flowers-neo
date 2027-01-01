package ru.mihadge.diversity_of_flowers_neo.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FlowerBlock;
import net.minecraft.world.level.block.state.BlockState;

public class ModTrapEndFlower extends FlowerBlock {

    public ModTrapEndFlower(Holder<MobEffect> effect, float duration,
                            Properties properties) {
        super(effect, duration, properties);
    }

    @Override
    protected boolean mayPlaceOn(BlockState state, BlockGetter level, BlockPos pos) {
        return state.is(Blocks.END_STONE)
                || super.mayPlaceOn(state, level, pos);
    }

    @Override
    protected void entityInside(BlockState state, Level level,
                                BlockPos pos, Entity entity) {

        super.entityInside(state, level, pos, entity);

        if (!level.isClientSide && entity instanceof LivingEntity living) {
            living.addEffect(
                    new MobEffectInstance(MobEffects.WITHER, 40, 1)
            );
        }
    }
}