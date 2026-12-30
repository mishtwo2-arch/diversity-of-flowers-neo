package ru.mihadge.diversity_of_flowers_neo.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FlowerBlock;
import net.minecraft.world.level.block.state.BlockState;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;

public class ModNetherFlower extends FlowerBlock {

    public ModNetherFlower(Holder<MobEffect> effect, float duration,
                           Properties properties) {
        super(effect, duration, properties);
    }

    @Override
    protected boolean mayPlaceOn(BlockState state, BlockGetter level, BlockPos pos) {
        return state.is(Blocks.NETHERRACK)
                || state.is(Blocks.CRIMSON_NYLIUM)
                || super.mayPlaceOn(state, level, pos);
    }

    @Override
    public void animateTick(BlockState state, Level level,
                            BlockPos pos, RandomSource random) {

        if (random.nextInt(5) == 0) {

            Vec3 offset = state.getOffset(level, pos);

            level.addParticle(
                    ParticleTypes.SMALL_FLAME,
                    pos.getX() + 0.5 + offset.x,
                    pos.getY() + 0.7,
                    pos.getZ() + 0.5 + offset.z,
                    0.0, 0.02, 0.0
            );
        }
    }

    @Override
    protected void entityInside(BlockState state, Level level,
                                BlockPos pos, Entity entity) {

        super.entityInside(state, level, pos, entity);

        if (!level.isClientSide
                && entity instanceof LivingEntity
                && !entity.isSteppingCarefully()) {

            entity.hurt(level.damageSources().hotFloor(), 1.0F);
        }
    }

}