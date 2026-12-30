<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import SkeletonBlock from '../components/SkeletonBlock.vue'
const router = useRouter()
const loading = ref(true)
const error = ref('')
const orders = ref([])
const search = ref('')
const selectedStatus = ref('All')
const selectedPeriod = ref('6months')
const expandedOrder = ref(null)
const showFilters = ref(false)
const ratings = ref({})
const reviews = ref({})
// Order statuses
const statuses = ['All', 'Pending', 'Confirmed', 'Processing', 'Shipped', 'Delivered', 'Cancelled']
// Fetch orders
const getMyOrders = async () => {
    loading.value = true
    error.value = ''
    try {
        const response = await fetch('/api/method/buy_new.api.get_my_orders', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                Accept: 'application/json'
            }
        })
        if ([401, 403].includes(response.status)) {
            await router.replace('/login')
            return
        }
        const result = await response.json()
        if (!response.ok || result.exc || result.exception) {
            throw new Error(result.message || 'Unable to load your orders.')
        }
        orders.value = Array.isArray(result.message) ? result.message : []
    } catch (err) {
        console.error('Orders Error:', err)
        error.value = err.message || 'Unable to load your orders.'
    } finally {
        loading.value = false
    }
}
// Search and filter
const filteredOrders = computed(() => {
    const query = search.value.toLowerCase().trim()
    const now = new Date()
    return orders.value.filter((order) => {
        const status = String(order.order_status || 'Pending').toLowerCase()
        const matchesStatus = selectedStatus.value === 'All' || status === selectedStatus.value.toLowerCase()
        const matchesSearch =
            !query ||
            String(order.name || '')
                .toLowerCase()
                .includes(query) ||
            (order.items || []).some((item) =>
                String(item.product_name || item.product || '')
                    .toLowerCase()
                    .includes(query)
            )
        let matchesPeriod = true
        if (selectedPeriod.value !== 'all' && order.creation) {
            const orderDate = new Date(String(order.creation).replace(' ', 'T'))
            const cutoff = new Date(now)
            if (selectedPeriod.value === '30days') {
                cutoff.setDate(cutoff.getDate() - 30)
            }
            if (selectedPeriod.value === '6months') {
                cutoff.setMonth(cutoff.getMonth() - 6)
            }
            if (selectedPeriod.value === '1year') {
                cutoff.setFullYear(cutoff.getFullYear() - 1)
            }
            matchesPeriod = !Number.isNaN(orderDate.getTime()) && orderDate >= cutoff
        }
        return matchesStatus && matchesSearch && matchesPeriod
    })
})
// Format price
const formatPrice = (value) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 2
    }).format(Number(value || 0))
}
// Format date
const formatDate = (value) => {
    if (!value) return ''
    const date = new Date(String(value).replace(' ', 'T'))
    if (Number.isNaN(date.getTime())) return ''
    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: '2-digit'
    })
}
// Format date and time
const formatDateTime = (value) => {
    if (!value) return 'Not available'
    const date = new Date(String(value).replace(' ', 'T'))
    if (Number.isNaN(date.getTime())) {
        return 'Not available'
    }
    return date.toLocaleString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    })
}
// Get order title
const getOrderTitle = (order) => {
    const status = order.order_status || 'Pending'
    const value = status.toLowerCase()
    let date = ''
    if (value === 'delivered') {
        date = order.delivered_on || order.delivered_at
    }
    if (value === 'cancelled') {
        date = order.cancelled_on || order.cancelled_at
    }
    if (value === 'shipped') {
        date = order.shipped_on || order.shipped_at
    }
    if (value === 'confirmed') {
        date = order.confirmed_on || order.confirmed_at
    }
    const formattedDate = formatDate(date)
    return formattedDate ? `${status} on ${formattedDate}` : status
}
// Order message
const statusMessage = (status) => {
    switch (String(status || '').toLowerCase()) {
        case 'delivered':
            return 'Your order has been delivered'
        case 'cancelled':
            return 'Your order was cancelled'
        case 'shipped':
            return 'Your order is on the way'
        case 'processing':
            return 'Your order is being prepared'
        case 'confirmed':
            return 'Your order is confirmed'
        default:
            return 'Waiting for order confirmation'
    }
}
// Status colors
const statusColor = (status) => {
    switch (String(status || '').toLowerCase()) {
        case 'delivered':
            return 'bg-green-50 text-green-700'
        case 'cancelled':
            return 'bg-red-50 text-red-600'
        case 'shipped':
            return 'bg-blue-50 text-blue-700'
        case 'confirmed':
            return 'bg-[#82103c]/10 text-[#82103c]'
        case 'processing':
            return 'bg-purple-50 text-purple-700'
        default:
            return 'bg-yellow-50 text-yellow-700'
    }
}
// Toggle order details
const toggleOrder = (orderName) => {
    expandedOrder.value = expandedOrder.value === orderName ? null : orderName
}
// Reset filters
const resetFilters = () => {
    search.value = ''
    selectedStatus.value = 'All'
    selectedPeriod.value = '6months'
    showFilters.value = false
}
// Set rating
const setRating = (orderName, star) => {
    ratings.value[orderName] = star
}
// Navigation
const goToProfile = () => {
    router.push('/profilepage')
}
const goToProducts = () => {
    router.push('/products')
}
onMounted(getMyOrders)
</script>
<template>
    <main class="min-h-screen w-full max-w-none bg-white">
        <!-- Header -->
        <header class="flex items-center justify-between border-b border-gray-200 px-4 py-4 sm:px-6 lg:px-8">
            <div class="flex items-center gap-3">
                <button
                    type="button"
                    @click="goToProfile"
                    aria-label="Back to profile"
                    class="flex h-9 w-9 items-center justify-center rounded-lg text-[#82103c] transition hover:bg-[#82103c]/10"
                >
                    <i class="fas fa-arrow-left text-lg"></i>
                </button>
                <h1 class="text-xl font-bold text-[#82103c] lg:text-2xl"> My Orders </h1>
            </div>
            <button
                type="button"
                @click="getMyOrders"
                :disabled="loading"
                aria-label="Refresh orders"
                class="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-[#82103c] transition hover:bg-[#82103c]/10 disabled:opacity-50"
            >
                <i class="fas fa-sync-alt" :class="{ 'animate-spin': loading }"></i>
                <span class="hidden sm:inline"> Refresh </span>
            </button>
        </header>
        <!-- Search and filters -->
        <section class="border-b border-gray-200 bg-white px-4 pt-4 sm:px-6 lg:px-8 lg:pt-6">
            <div class="flex items-center gap-3 lg:gap-5">
                <div class="relative min-w-0 flex-1">
                    <i class="fas fa-search absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"></i>
                    <input
                        v-model="search"
                        type="search"
                        aria-label="Search orders"
                        placeholder="Search your order here"
                        class="h-11 w-full rounded-xl border border-gray-300 bg-white pl-11 pr-4 text-sm text-gray-900 outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-[#82103c]/10 lg:h-12 lg:text-base"
                    />
                </div>
                <button
                    type="button"
                    @click="showFilters = !showFilters"
                    :aria-expanded="showFilters"
                    :class="[
                        'flex h-11 shrink-0 items-center gap-2 rounded-xl border px-3 text-sm font-semibold transition lg:h-12 lg:px-6',
                        showFilters
                            ? 'border-[#82103c] bg-[#82103c] text-white'
                            : 'border-[#82103c] text-[#82103c] hover:bg-[#82103c]/5'
                    ]"
                >
                    <i class="fas fa-sliders-h"></i>
                    Filters
                </button>
            </div>
            <!-- Filter options -->
            <div v-if="showFilters" class="mt-4 rounded-xl border border-[#82103c]/20 bg-[#82103c]/5 p-4">
                <div class="mb-4 flex items-center justify-between">
                    <h3 class="font-bold text-[#82103c]"> Filter Orders </h3>
                    <button
                        type="button"
                        @click="resetFilters"
                        class="text-sm font-semibold text-[#82103c] hover:underline"
                    >
                        Clear All
                    </button>
                </div>
                <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    <div>
                        <label for="order-status" class="mb-2 block text-sm font-medium text-gray-700">
                            Order Status
                        </label>
                        <select
                            id="order-status"
                            v-model="selectedStatus"
                            class="h-11 w-full rounded-lg border border-gray-300 bg-white px-3 text-sm outline-none focus:border-[#82103c]"
                        >
                            <option v-for="status in statuses" :key="status" :value="status">
                                {{ status }}
                            </option>
                        </select>
                    </div>
                    <div>
                        <label for="order-time" class="mb-2 block text-sm font-medium text-gray-700">
                            Order Time
                        </label>
                        <select
                            id="order-time"
                            v-model="selectedPeriod"
                            class="h-11 w-full rounded-lg border border-gray-300 bg-white px-3 text-sm outline-none focus:border-[#82103c]"
                        >
                            <option value="30days"> Last 30 Days </option>
                            <option value="6months"> Last 6 Months </option>
                            <option value="1year"> Last 1 Year </option>
                            <option value="all"> All Time </option>
                        </select>
                    </div>
                </div>
                <button
                    type="button"
                    @click="showFilters = false"
                    class="mt-4 w-full rounded-lg bg-[#82103c] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#650b2e] sm:w-auto"
                >
                    Apply Filters
                </button>
            </div>
            <!-- Status tabs -->
            <div
                class="flex items-center gap-2 overflow-x-auto py-4 scrollbar-none [&::-webkit-scrollbar]:hidden lg:gap-3"
            >
                <button
                    v-for="status in statuses"
                    :key="status"
                    type="button"
                    @click="selectedStatus = status"
                    :aria-pressed="selectedStatus === status"
                    :class="[
                        'shrink-0 whitespace-nowrap rounded-lg border px-4 py-2 text-sm font-medium transition lg:px-5',
                        selectedStatus === status
                            ? 'border-[#82103c] bg-[#82103c] text-white'
                            : 'border-gray-200 bg-white text-gray-700 hover:border-[#82103c] hover:text-[#82103c]'
                    ]"
                >
                    {{ status }}
                </button>
            </div>
        </section>
        <!-- Loading -->
        <div v-if="loading" class="px-4 sm:px-6 lg:px-8">
            <div v-for="n in 5" :key="n" class="flex items-center gap-4 border-b border-gray-100 py-5">
                <SkeletonBlock class="h-20 w-20 shrink-0 rounded-xl" />
                <div class="flex-1 space-y-3">
                    <SkeletonBlock class="h-4 w-2/5 rounded" />
                    <SkeletonBlock class="h-3 w-4/5 rounded" />
                </div>
            </div>
        </div>
        <!-- Error -->
        <div v-else-if="error" class="px-4 py-16 text-center">
            <i class="fas fa-exclamation-circle mb-4 text-4xl text-red-500"></i>
            <p class="text-sm font-medium text-red-600">
                {{ error }}
            </p>
            <button
                type="button"
                @click="getMyOrders"
                class="mt-5 rounded-lg bg-[#82103c] px-6 py-3 text-sm font-semibold text-white"
            >
                Try Again
            </button>
        </div>
        <!-- No orders -->
        <div v-else-if="orders.length === 0" class="px-4 py-20 text-center">
            <div class="mx-auto flex h-24 w-24 items-center justify-center rounded-full bg-[#82103c]/10">
                <i class="fas fa-shopping-bag text-4xl text-[#82103c]"></i>
            </div>
            <h2 class="mt-5 text-xl font-bold text-gray-900"> No Orders Yet </h2>
            <p class="mt-2 text-sm text-gray-500"> You have not placed any orders yet. </p>
            <button
                type="button"
                @click="goToProducts"
                class="mt-6 rounded-lg bg-[#ffcc00] px-8 py-3 text-sm font-bold text-[#82103c] transition hover:bg-yellow-400"
            >
                Start Shopping
            </button>
        </div>
        <!-- No matching orders -->
        <div v-else-if="filteredOrders.length === 0" class="px-4 py-16 text-center">
            <i class="fas fa-search mb-4 text-4xl text-gray-300"></i>
            <h2 class="text-lg font-semibold text-gray-900"> No matching orders found </h2>
            <p class="mt-2 text-sm text-gray-500"> Try another search or filter. </p>
            <button
                type="button"
                @click="resetFilters"
                class="mt-5 rounded-lg border border-[#82103c] px-5 py-2 text-sm font-semibold text-[#82103c]"
            >
                Clear Filters
            </button>
        </div>
        <!-- Orders -->
        <section v-else>
            <div class="hidden items-center justify-between border-b border-gray-200 bg-gray-50 px-8 py-3 lg:flex">
                <h2 class="text-sm font-semibold text-[#82103c]"> Your Orders </h2>
                <p class="text-sm text-gray-500"> Showing {{ filteredOrders.length }} of {{ orders.length }} orders </p>
            </div>
            <article v-for="order in filteredOrders" :key="order.name" class="border-b border-gray-200 bg-white">
                <!-- Order row -->
                <button
                    type="button"
                    @click="toggleOrder(order.name)"
                    :aria-expanded="expandedOrder === order.name"
                    class="group flex w-full items-center gap-4 px-4 py-4 text-left transition hover:bg-[#82103c]/2.5 sm:px-6 lg:gap-6 lg:px-8 lg:py-5"
                >
                    <!-- Product image -->
                    <div
                        class="flex h-19 w-19 shrink-0 items-center justify-center overflow-hidden rounded-xl bg-gray-100 p-2 sm:h-20 sm:w-20 lg:h-24 lg:w-24"
                    >
                        <img
                            v-if="order.items?.[0]?.product_image"
                            :src="order.items[0].product_image"
                            :alt="order.items[0].product_name || 'Product'"
                            loading="lazy"
                            class="h-full w-full object-contain mix-blend-multiply transition-transform duration-300 group-hover:scale-105"
                        />
                        <i v-else class="fas fa-box text-2xl text-gray-300"></i>
                    </div>
                    <!-- Product information -->
                    <div class="min-w-0 flex-1">
                        <h3 class="truncate text-base font-bold text-[#82103c] lg:text-lg">
                            {{ getOrderTitle(order) }}
                        </h3>
                        <p class="mt-1 truncate text-sm text-gray-500 lg:text-base">
                            {{
                                String(order.order_status || '').toLowerCase() === 'cancelled'
                                    ? 'Your order was cancelled'
                                    : order.items?.[0]?.product_name ||
                                      order.items?.[0]?.product ||
                                      'Product information unavailable'
                            }}
                        </p>
                        <p v-if="order.items?.length > 1" class="mt-1 text-xs text-gray-500">
                            + {{ order.items.length - 1 }} more items
                        </p>
                        <p class="mt-2 hidden text-xs text-gray-500 lg:block"> Order ID: {{ order.name }} </p>
                        <p class="mt-1 hidden text-xs text-gray-400 lg:block">
                            Placed on {{ formatDateTime(order.creation) }}
                        </p>
                    </div>
                    <!-- Desktop price -->
                    <div class="hidden w-36 shrink-0 text-center lg:block">
                        <p class="text-xs text-gray-500"> Total Amount </p>
                        <p class="mt-1 text-base font-bold text-gray-900">
                            {{ formatPrice(order.grand_total) }}
                        </p>
                    </div>
                    <!-- Desktop status -->
                    <div class="hidden w-36 shrink-0 justify-center lg:flex">
                        <span :class="['rounded-lg px-4 py-2 text-xs font-semibold', statusColor(order.order_status)]">
                            {{ order.order_status || 'Pending' }}
                        </span>
                    </div>
                    <!-- Arrow -->
                    <i
                        :class="[
                            'fas fa-chevron-right shrink-0 text-sm text-[#82103c] transition-transform duration-300',
                            expandedOrder === order.name ? 'rotate-90' : ''
                        ]"
                    ></i>
                </button>
                <!-- Rate and review -->
                <div
                    v-if="String(order.order_status || '').toLowerCase() === 'delivered'"
                    class="mx-4 mb-4 rounded-lg bg-gray-50 px-3 py-3 sm:mx-6 lg:mx-8"
                >
                    <div class="flex flex-wrap items-center justify-between gap-2">
                        <span class="text-sm font-medium text-gray-800"> Rate &amp; Review </span>
                        <div class="flex items-center gap-2 sm:gap-4">
                            <button
                                v-for="star in 5"
                                :key="star"
                                type="button"
                                @click="setRating(order.name, star)"
                                :aria-label="`${star} stars`"
                                :aria-pressed="ratings[order.name] === star"
                                class="flex h-8 w-7 items-center justify-center transition hover:scale-110"
                            >
                                <i
                                    :class="[
                                        'fa-star text-xl',
                                        ratings[order.name] >= star ? 'fas text-[#ffcc00]' : 'far text-gray-500'
                                    ]"
                                ></i>
                            </button>
                        </div>
                    </div>
                    <div v-if="ratings[order.name]" class="mt-3">
                        <textarea
                            v-model="reviews[order.name]"
                            rows="3"
                            placeholder="Write your review..."
                            class="w-full resize-none rounded-lg border border-gray-200 bg-white p-3 text-sm outline-none focus:border-[#82103c]"
                        ></textarea>
                        <p class="mt-1 text-xs text-gray-500"> Unsaved review draft. </p>
                    </div>
                </div>
                <!-- Expanded order details -->
                <div v-if="expandedOrder === order.name" class="border-t border-gray-200 bg-gray-50 p-4 sm:p-6 lg:p-8">
                    <div class="mb-5 flex items-center justify-between">
                        <h3 class="border-l-4 border-[#82103c] pl-3 text-lg font-bold text-[#82103c]">
                            Order Details
                        </h3>
                        <button
                            type="button"
                            @click="toggleOrder(order.name)"
                            aria-label="Close order details"
                            class="flex h-9 w-9 items-center justify-center rounded-full bg-white text-[#82103c] hover:bg-[#82103c]/10"
                        >
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
                        <div class="space-y-4 lg:col-span-2">
                            <!-- Order information -->
                            <div class="rounded-xl border border-gray-200 bg-white p-4 sm:p-5">
                                <div class="flex flex-wrap items-center justify-between gap-3">
                                    <div>
                                        <p class="text-xs text-gray-500"> Order ID </p>
                                        <p class="mt-1 break-all font-bold text-gray-900">
                                            {{ order.name }}
                                        </p>
                                    </div>
                                    <span
                                        :class="[
                                            'rounded-lg px-3 py-2 text-xs font-semibold',
                                            statusColor(order.order_status)
                                        ]"
                                    >
                                        {{ order.order_status || 'Pending' }}
                                    </span>
                                </div>
                                <div class="mt-4 border-t border-gray-100 pt-4">
                                    <p class="text-xs text-gray-500"> Order Placed </p>
                                    <p class="mt-1 text-sm font-medium text-gray-800">
                                        {{ formatDateTime(order.creation) }}
                                    </p>
                                </div>
                                <div class="mt-4 flex items-center gap-3">
                                    <i class="fas fa-info-circle text-[#82103c]"></i>
                                    <p class="text-sm text-gray-700">
                                        {{ statusMessage(order.order_status) }}
                                    </p>
                                </div>
                            </div>
                            <!-- Ordered products -->
                            <div class="rounded-xl border border-gray-200 bg-white p-4 sm:p-5">
                                <h4 class="mb-4 font-bold text-[#82103c]"> Ordered Products </h4>
                                <div
                                    v-for="(item, index) in order.items || []"
                                    :key="item.name || index"
                                    class="flex items-center gap-4 border-b border-gray-100 py-4 last:border-b-0"
                                >
                                    <div
                                        class="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-gray-100 p-2 sm:h-20 sm:w-20"
                                    >
                                        <img
                                            v-if="item.product_image"
                                            :src="item.product_image"
                                            :alt="item.product_name || 'Product'"
                                            class="h-full w-full object-contain mix-blend-multiply"
                                        />
                                        <i v-else class="fas fa-image text-2xl text-gray-300"></i>
                                    </div>
                                    <div class="min-w-0 flex-1">
                                        <h4 class="wrap-break-word text-sm font-semibold text-gray-900 sm:text-base">
                                            {{ item.product_name || item.product || 'Product' }}
                                        </h4>
                                        <p class="mt-1 text-xs text-gray-500 sm:text-sm">
                                            Quantity: {{ item.quantity || 1 }}
                                        </p>
                                        <p class="mt-1 font-bold text-[#82103c]">
                                            {{
                                                formatPrice(
                                                    item.amount ??
                                                        Number(item.selling_price || 0) * Number(item.quantity || 1)
                                                )
                                            }}
                                        </p>
                                    </div>
                                </div>
                                <p v-if="!order.items?.length" class="text-sm text-gray-500">
                                    Product information is not available.
                                </p>
                            </div>
                            <!-- Delivery address -->
                            <div class="rounded-xl border border-gray-200 bg-white p-4 sm:p-5">
                                <h4 class="mb-4 flex items-center gap-2 font-bold text-[#82103c]">
                                    <i class="fas fa-map-marker-alt"></i>
                                    Delivery Address
                                </h4>
                                <p class="wrap-break-word text-sm font-semibold text-gray-900">
                                    {{ order.customer_name || 'Not available' }}
                                </p>
                                <p class="mt-2 wrap-break-word text-sm leading-6 text-gray-600">
                                    {{ order.address || 'Not available' }}
                                </p>
                                <p class="text-sm leading-6 text-gray-600">
                                    {{ [order.city, order.state, order.pincode].filter(Boolean).join(', ') }}
                                </p>
                                <div class="mt-4 space-y-2">
                                    <p class="flex items-center gap-2 text-sm text-gray-700">
                                        <i class="fas fa-phone text-xs text-[#82103c]"></i>
                                        {{ order.phone || 'Not available' }}
                                    </p>
                                    <p class="flex items-center gap-2 break-all text-sm text-gray-700">
                                        <i class="fas fa-envelope text-xs text-[#82103c]"></i>
                                        {{ order.email || 'Not available' }}
                                    </p>
                                </div>
                            </div>
                        </div>
                        <!-- Payment details -->
                        <div class="self-start overflow-hidden rounded-xl border border-gray-200 bg-white">
                            <h4 class="flex items-center gap-2 bg-[#82103c] px-5 py-4 font-semibold text-white">
                                <i class="fas fa-credit-card text-[#ffcc00]"></i>
                                Payment Details
                            </h4>
                            <div class="space-y-5 p-5">
                                <div class="flex justify-between gap-4">
                                    <span class="text-sm text-gray-500"> Payment Method </span>
                                    <span class="text-right text-sm font-semibold text-gray-900">
                                        {{ order.payment_method || 'Not available' }}
                                    </span>
                                </div>
                                <div class="flex justify-between gap-4">
                                    <span class="text-sm text-gray-500"> Payment Status </span>
                                    <span
                                        :class="[
                                            'text-sm font-semibold',
                                            String(order.payment_status || '').toLowerCase() === 'paid'
                                                ? 'text-green-600'
                                                : 'text-amber-600'
                                        ]"
                                    >
                                        {{ order.payment_status || 'Not available' }}
                                    </span>
                                </div>
                                <div class="flex justify-between gap-4">
                                    <span class="text-sm text-gray-500"> Subtotal </span>
                                    <span class="text-sm font-medium text-gray-900">
                                        {{ formatPrice(order.subtotal) }}
                                    </span>
                                </div>
                                <div class="flex justify-between gap-4">
                                    <span class="text-sm text-gray-500"> Delivery Charges </span>
                                    <span
                                        v-if="order.delivery_charge != null && Number(order.delivery_charge) === 0"
                                        class="text-sm font-semibold text-green-600"
                                    >
                                        FREE
                                    </span>
                                    <span v-else class="text-sm font-medium text-gray-900">
                                        {{
                                            order.delivery_charge == null
                                                ? 'Not available'
                                                : formatPrice(order.delivery_charge)
                                        }}
                                    </span>
                                </div>
                                <div class="flex justify-between gap-4 border-t border-dashed border-gray-300 pt-4">
                                    <span class="font-bold text-gray-900"> Total Amount </span>
                                    <span class="text-lg font-bold text-[#82103c]">
                                        {{ formatPrice(order.grand_total) }}
                                    </span>
                                </div>
                            </div>
                        </div>
                    </div>
                    <button
                        type="button"
                        @click="toggleOrder(order.name)"
                        class="mt-5 flex w-full items-center justify-center gap-2 rounded-lg bg-[#ffcc00] py-3 text-sm font-bold text-[#82103c] transition hover:bg-yellow-400"
                    >
                        Hide Details
                        <i class="fas fa-chevron-up text-xs"></i>
                    </button>
                </div>
            </article>
        </section>
    </main>
</template>
