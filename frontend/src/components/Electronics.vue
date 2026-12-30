<template>
    <section class="w-full overflow-hidden bg-white py-3">
        <div class="banner-wrapper overflow-hidden">
            <div class="banner-track flex w-max gap-3 px-3">
                <!-- Original banners + duplicate banners for seamless loop -->
                <template v-for="(banner, index) in loopBanners" :key="`${banner.id}-${index}`">
                    <div
                        class="relative h-45 w-[85vw] max-w-115 shrink-0 overflow-hidden rounded-2xl border border-[#b56b50] shadow-sm sm:h-55 sm:w-115"
                        :style="{ backgroundColor: banner.bgColor }"
                    >
                        <div class="absolute inset-0 flex">
                            <!-- Banner Content -->
                            <div
                                v-if="banner.title"
                                class="z-10 flex w-1/2 flex-col justify-center px-4 sm:px-6"
                                :class="banner.image ? '' : 'w-full'"
                            >
                                <p v-if="banner.brand" class="mb-3 text-xs font-bold tracking-widest text-[#a34c3d]">
                                    {{ banner.brand }}
                                </p>
                                <h2 class="font-serif text-xl font-bold leading-tight text-[#914737] sm:text-2xl">
                                    {{ banner.title }}
                                </h2>
                                <p v-if="banner.subtitle" class="mt-2 font-serif text-lg text-[#914737]">
                                    {{ banner.subtitle }}
                                </p>
                                <p v-if="banner.offer" class="mt-1 font-serif text-lg font-bold text-[#a34c3d]">
                                    {{ banner.offer }}
                                </p>
                            </div>
                            <!-- Banner Image -->
                            <div v-if="banner.image" class="h-full" :class="banner.title ? 'w-1/2' : 'w-full'">
                                <img
                                    :src="banner.image"
                                    :alt="banner.alt || banner.title"
                                    class="h-full w-full object-cover"
                                    @error="$event.currentTarget.style.display = 'none'"
                                />
                            </div>
                        </div>
                    </div>
                </template>
            </div>
        </div>
    </section>
</template>
<script setup>
import { ref, computed } from 'vue'
const banners = ref([
    {
        id: 1,
        brand: 'METRO · MOCHI',
        title: 'Heels, sandals...',
        offer: 'Min. 55% Off',
        image: 'https://rukminim2.flixcart.com/image/1366/1366/xif0q/computer/z/o/d/-original-imahsfp84myexzpf.jpeg?q=90',
        alt: 'Heels and sandals',
        bgColor: '#f5f1dc'
    },
    {
        id: 2,
        title: 'Korean store',
        subtitle: 'Dresses, t-shirts...',
        offer: 'From ₹149',
        image: '/images/korean-banner.jpg',
        alt: 'Korean fashion collection',
        bgColor: '#f7f1e6'
    },
    {
        id: 3,
        title: 'Fashion Collection',
        subtitle: 'Latest styles...',
        offer: 'From ₹199',
        image: '/images/korean-banner.jpg',
        alt: 'Fashion collection',
        bgColor: '#f7f1e6'
    },
    {
        id: 4,
        image: '/images/autumn-banner.jpg',
        alt: 'Autumn winter collection',
        bgColor: '#eee7dc'
    },
    {
        id: 5,
        brand: 'ELECTRONICS',
        title: 'Latest Laptops',
        subtitle: 'Powerful Performance...',
        offer: 'Best Deals',
        image: 'https://rukminim2.flixcart.com/image/1366/1366/xif0q/computer/z/o/d/-original-imahsfp84myexzpf.jpeg?q=90',
        alt: 'Laptop collection',
        bgColor: '#e8edf5'
    }
])
// Duplicate banners for continuous loop
const loopBanners = computed(() => [...banners.value, ...banners.value])
// Add new banner dynamically
function addBanner() {
    banners.value.push({
        id: Date.now(),
        title: 'New Collection',
        subtitle: 'Latest fashion...',
        offer: 'From ₹199',
        image: '/images/new-banner.jpg',
        alt: 'New collection',
        bgColor: '#f7f1e6'
    })
}
</script>
<style scoped>
.banner-track {
    animation: bannerLoop 35s linear infinite;
}
.banner-wrapper:hover .banner-track {
    animation-play-state: paused;
}
@keyframes bannerLoop {
    from {
        transform: translateX(0);
    }
    to {
        transform: translateX(-50%);
    }
}
@media (prefers-reduced-motion: reduce) {
    .banner-track {
        animation: none;
    }
}
</style>
