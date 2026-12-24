<template>
    <div class="buynew-skeleton" :class="$attrs.class" aria-hidden="true"></div>
</template>

<script setup>
defineOptions({
    inheritAttrs: false
})
</script>

<style scoped>
.buynew-skeleton {
    position: relative;
    overflow: hidden;
    background: #f0f1f3;
}

.buynew-skeleton::after {
    position: absolute;
    inset: 0;
    content: '';
    transform: translateX(-100%);
    background: linear-gradient(90deg,
            transparent,
            rgb(255 255 255 / 75%),
            transparent);
    animation: buynew-shimmer 1.4s ease-in-out infinite;
}

@keyframes buynew-shimmer {
    to {
        transform: translateX(100%);
    }
}

@media (prefers-reduced-motion: reduce) {
    .buynew-skeleton::after {
        animation: none;
    }
}
</style>
