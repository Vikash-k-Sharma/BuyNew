<template>
    <section class="w-full overflow-hidden bg-white py-3">
        <div class="flex gap-3 overflow-x-auto px-3 scrollbar-hide snap-x snap-mandatory">

            <!-- Dynamic Banners -->
            <div v-for="banner in banners" :key="banner.id"
                class="relative h-[180px] min-w-[85%] overflow-hidden rounded-2xl border border-[#b56b50] shadow-sm sm:h-[220px] sm:min-w-[460px] snap-start"
                :style="{ backgroundColor: banner.bgColor }">
                <div class="absolute inset-0 flex">

                    <!-- Banner Content -->
                    <div v-if="banner.title" class="z-10 flex w-1/2 flex-col justify-center px-4 sm:px-6"
                        :class="banner.image ? '' : 'w-full'">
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
                        <img :src="banner.image" :alt="banner.alt || banner.title" class="h-full w-full object-cover"
                            @error="$event.currentTarget.style.display = 'none'" />
                    </div>

                </div>
            </div>

        </div>
    </section>
</template>

<script setup>
import { ref } from 'vue'

const banners = ref([
    {
        id: 1,
        brand: 'METRO · MOCHI',
        title: 'Heels, sandals...',
        offer: 'Min. 55% Off',
        image: '/images/heels-banner.jpg',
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
        id: 2,
        title: 'Korean store',
        subtitle: 'Dresses, t-shirts...',
        offer: 'From ₹149',
        image: '/images/korean-banner.jpg',
        alt: 'Korean fashion collection',
        bgColor: '#f7f1e6'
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
        image: '/images/autumn-banner.jpg',
        alt: 'Autumn winter collection',
        bgColor: '#eee7dc'
    }
])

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
.scrollbar-hide {
    -ms-overflow-style: none;
    scrollbar-width: none;
}

.scrollbar-hide::-webkit-scrollbar {
    display: none;
}
</style>
