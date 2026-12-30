<template>
    <div class="sticky top-29 z-40 w-full border-b border-gray-200 bg-white shadow-sm md:top-16">
        <div class="flex w-full items-center justify-between gap-1 overflow-x-auto px-2 scrollbar-hide">
            <div
                v-for="(category, index) in categories"
                :key="category.name"
                @click="handleCategoryClick(category)"
                class="group flex min-w-19 flex-1 cursor-pointer flex-col items-center justify-center gap-1 px-2 transition-all duration-300"
                :class="isScrolled ? 'py-2' : 'pt-2 pb-1'"
            >
                <!-- Icon -->
                <div
                    :class="[
                        'flex items-center justify-center overflow-hidden bg-transparent transition-all duration-300',
                        isScrolled ? 'h-0 w-11 opacity-0' : 'h-10 w-11 opacity-100'
                    ]"
                >
                    <i
                        :class="[
                            category.icon,
                            'text-[22px] transition-colors duration-200',
                            activeCategory === index ? 'text-[#780D32]' : 'text-gray-700 group-hover:text-[#780D32]'
                        ]"
                    ></i>
                </div>
                <!-- Category Name -->
                <span
                    :class="[
                        'whitespace-nowrap text-sm transition-colors duration-300',
                        activeCategory === index
                            ? 'font-bold text-[#780D32]'
                            : 'font-medium text-gray-700 group-hover:text-[#780D32]'
                    ]"
                >
                    {{ category.name }}
                </span>
                <!-- Active Underline -->
                <div
                    :class="[
                        'h-1 w-full rounded-full transition-all duration-300',
                        activeCategory === index ? 'bg-[#780D32]' : 'bg-transparent'
                    ]"
                ></div>
            </div>
        </div>
    </div>
</template>
<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
const router = useRouter()
const route = useRoute()
const activeCategory = ref(2)
const isScrolled = ref(false)
const categories = [
    { name: 'For You', icon: 'fas fa-shopping-bag', path: '/home' },
    { name: 'Fashion', icon: 'fas fa-tshirt', path: '/fashion' },
    { name: 'Mobiles', icon: 'fas fa-mobile-alt', path: '/mobile' },
    { name: 'Electronics', icon: 'fas fa-laptop', path: '/electronics' },
    { name: 'Beauty', icon: 'fas fa-pump-soap', path: '/beauty' },
    { name: 'Sports & fitness', icon: 'fas fa-baseball-bat-ball', path: '/sports' },
    { name: 'Furniture', icon: 'fas fa-chair', path: '/furniture' },
    { name: 'Books', icon: 'fas fa-book', path: '/books' },
    { name: '2 Wheelers', icon: 'fas fa-motorcycle', path: '/two-wheelers' }
]
// Category Navigation
const handleCategoryClick = (category) => {
    router.push(category.path)
}
// Update Active Category
watch(
    () => route.path,
    (path) => {
        const index = categories.findIndex((category) => category.path === path)
        activeCategory.value = index !== -1 ? index : -1
    },
    { immediate: true }
)
// Handle Page Scroll
const handleScroll = () => {
    isScrolled.value = window.scrollY > 50
}
onMounted(() => {
    window.addEventListener('scroll', handleScroll, { passive: true })
    handleScroll()
})
onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
})
</script>
<style scoped>
.scrollbar-hide {
    scrollbar-width: none;
    -ms-overflow-style: none;
}
.scrollbar-hide::-webkit-scrollbar {
    display: none;
}
</style>
