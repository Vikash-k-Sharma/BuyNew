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

const statuses = [
    'All',
    'Pending',
    'Confirmed',
    'Processing',
    'Shipped',
    'Delivered',
    'Cancelled'
]

const getMyOrders = async () => {
    loading.value = true
    error.value = ''

    try {
        const response = await fetch(
            '/api/method/buy_new.api.get_my_orders',
            {
                method: 'GET',
                credentials: 'same-origin',
                headers: {
                    Accept: 'application/json'
                }
            }
        )

        const result = await response.json()

        if (!response.ok || result.exc || result.exception) {
            if ([401, 403].includes(response.status)) {
                await router.replace('/login')
                return
            }

            throw new Error(
                result.message || 'Unable to load your orders.'
            )
        }

        orders.value = Array.isArray(result.message)
            ? result.message
            : []
    } catch (err) {
        console.error('Orders Error:', err)
        error.value = err.message || 'Unable to load your orders.'
    } finally {
        loading.value = false
    }
}

const filteredOrders = computed(() => {
    const query = search.value.toLowerCase().trim()
    const now = new Date()

    return orders.value.filter(order => {
        const status = String(order.order_status || 'Pending').toLowerCase()

        const matchesStatus =
            selectedStatus.value === 'All' ||
            status === selectedStatus.value.toLowerCase()

        const matchesSearch =
            !query ||
            String(order.name || '').toLowerCase().includes(query) ||
            (order.items || []).some(item =>
                String(item.product_name || '').toLowerCase().includes(query)
            )

        let matchesPeriod = true

        if (selectedPeriod.value !== 'all' && order.creation) {
            const orderDate = new Date(
                String(order.creation).replace(' ', 'T')
            )

            const days = selectedPeriod.value === '30days' ? 30 : 183
            const cutoff = new Date(now)

            cutoff.setDate(cutoff.getDate() - days)

            matchesPeriod =
                !Number.isNaN(orderDate.getTime()) &&
                orderDate >= cutoff
        }

        return matchesStatus && matchesSearch && matchesPeriod
    })
})

const formatPrice = (value) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 2
    }).format(Number(value || 0))
}

const formatDate = (value) => {
    if (!value) return 'Date not available'

    const date = new Date(String(value).replace(' ', 'T'))

    if (Number.isNaN(date.getTime())) {
        return 'Date not available'
    }

    return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })
}

const formatDateTime = (value) => {
    if (!value) return 'Date not available'

    const date = new Date(String(value).replace(' ', 'T'))

    if (Number.isNaN(date.getTime())) {
        return 'Date not available'
    }

    return date.toLocaleString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    })
}

const statusClass = (status) => {
    const value = String(status || 'Pending').toLowerCase()

    if (value === 'delivered') return 'bg-green-100 text-green-700'
    if (value === 'cancelled') return 'bg-red-100 text-red-700'
    if (value === 'shipped') return 'bg-blue-100 text-blue-700'
    if (value === 'processing') return 'bg-amber-100 text-amber-800'
    if (value === 'confirmed') return 'bg-cyan-100 text-cyan-800'

    return 'bg-yellow-100 text-yellow-800'
}

const statusIcon = (status) => {
    const value = String(status || 'Pending').toLowerCase()

    if (value === 'delivered') return 'fas fa-check'
    if (value === 'cancelled') return 'fas fa-times'
    if (value === 'shipped') return 'fas fa-truck'
    if (value === 'processing') return 'fas fa-clock'
    if (value === 'confirmed') return 'fas fa-check-circle'

    return 'fas fa-hourglass-half'
}

const statusMessage = (status) => {
    const value = String(status || 'Pending').toLowerCase()

    if (value === 'delivered') return 'Your order has been delivered'
    if (value === 'cancelled') return 'This order was cancelled'
    if (value === 'shipped') return 'Your order is on the way'
    if (value === 'processing') return 'Your order is being prepared'
    if (value === 'confirmed') return 'Your order is confirmed'

    return 'Waiting for order confirmation'
}

const toggleOrder = (orderName) => {
    expandedOrder.value =
        expandedOrder.value === orderName ? null : orderName
}

const goToProfile = () => {
    router.push('/profilepage')
}

const goToProducts = () => {
    router.push('/products')
}

onMounted(getMyOrders)
</script>

<template>
    <main class="min-h-screen bg-[#f5f6fa] px-3 py-5 sm:px-5 sm:py-7">
        <div class="mx-auto max-w-7xl">

            <div class="mb-5 flex items-center gap-2 text-sm text-gray-500">
                <button type="button" class="hover:text-[#82103c]" @click="router.push('/home')">
                    Home
                </button>

                <i class="fas fa-chevron-right text-[10px]"></i>

                <span class="font-medium text-gray-800">
                    My Orders
                </span>
            </div>

            <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
                <div>
                    <h1 class="text-2xl font-bold text-gray-900 sm:text-3xl">
                        My Orders
                    </h1>

                    <p class="mt-1 text-sm text-gray-500">
                        View and track all your BuyNew orders.
                    </p>
                </div>

                <button type="button" @click="goToProfile"
                    class="rounded-lg border border-gray-200 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 shadow-sm transition hover:border-[#82103c] hover:text-[#82103c]">
                    <i class="fas fa-user mr-2"></i>
                    My Profile
                </button>
            </div>

            <div class="mb-5 overflow-x-auto border-b border-gray-200">
                <div class="flex min-w-max items-center gap-2 sm:gap-7">
                    <button v-for="status in statuses" :key="status" type="button" @click="selectedStatus = status"
                        :class="[
                            'border-b-[3px] px-4 py-3 text-sm font-semibold transition',
                            selectedStatus === status
                                ? 'border-[#82103c] text-[#82103c]'
                                : 'border-transparent text-gray-600 hover:text-[#82103c]'
                        ]">
                        {{ status === 'All' ? 'All Orders' : status }}
                    </button>
                </div>
            </div>

            <div class="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div class="relative w-full sm:max-w-xl">
                    <i class="fas fa-search absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"></i>

                    <input v-model="search" type="search" placeholder="Search your orders (e.g. order ID, product name)"
                        class="w-full rounded-xl border border-gray-300 bg-white py-3 pl-11 pr-4 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-[#82103c]/10" />
                </div>

                <select v-model="selectedPeriod"
                    class="w-full rounded-xl border border-gray-300 bg-white px-4 py-3 text-sm text-gray-700 outline-none focus:border-[#82103c] sm:w-52">
                    <option value="30days">Last 30 Days</option>
                    <option value="6months">Last 6 Months</option>
                    <option value="all">All Time</option>
                </select>
            </div>

            <div v-if="loading" class="space-y-4">
                <div v-for="n in 3" :key="n"
                    class="overflow-hidden rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
                    <SkeletonBlock class="mb-5 h-5 w-64 rounded" />
                    <SkeletonBlock class="h-24 w-full rounded-xl" />
                </div>
            </div>

            <div v-else-if="error" class="rounded-2xl border border-red-200 bg-white p-10 text-center shadow-sm">
                <i class="fas fa-exclamation-circle text-3xl text-red-500"></i>

                <p class="mt-3 text-sm text-red-600">
                    {{ error }}
                </p>

                <button type="button" @click="getMyOrders"
                    class="mt-5 rounded-lg bg-[#82103c] px-6 py-2.5 text-sm font-semibold text-white hover:bg-[#6b0b30]">
                    Try Again
                </button>
            </div>

            <template v-else>

                <div class="mb-4 flex items-center justify-between">
                    <p class="text-sm text-gray-500">
                        Showing
                        <span class="font-semibold text-gray-900">
                            {{ filteredOrders.length }}
                        </span>
                        of
                        <span class="font-semibold text-gray-900">
                            {{ orders.length }}
                        </span>
                        orders
                    </p>

                    <button type="button" @click="getMyOrders"
                        class="text-sm font-semibold text-[#82103c] hover:underline">
                        <i class="fas fa-sync-alt mr-1"></i>
                        Refresh
                    </button>
                </div>

                <div v-if="orders.length === 0"
                    class="rounded-2xl border border-gray-200 bg-white px-5 py-16 text-center shadow-sm">
                    <div class="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-pink-50">
                        <i class="fas fa-shopping-bag text-3xl text-[#82103c]"></i>
                    </div>

                    <h2 class="mt-5 text-xl font-bold text-gray-900">
                        No Orders Yet
                    </h2>

                    <p class="mt-2 text-sm text-gray-500">
                        You have not placed any orders yet.
                    </p>

                    <button type="button" @click="goToProducts"
                        class="mt-6 rounded-lg bg-[#82103c] px-6 py-3 text-sm font-semibold text-white hover:bg-[#6b0b30]">
                        Start Shopping
                    </button>
                </div>

                <div v-else-if="filteredOrders.length === 0"
                    class="rounded-2xl border border-gray-200 bg-white p-12 text-center shadow-sm">
                    <i class="fas fa-search text-3xl text-gray-300"></i>

                    <h2 class="mt-3 font-semibold text-gray-800">
                        No matching orders found
                    </h2>

                    <p class="mt-1 text-sm text-gray-500">
                        Try another search or filter.
                    </p>
                </div>

                <div v-else class="space-y-5">

                    <article v-for="order in filteredOrders" :key="order.name"
                        class="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm transition hover:shadow-md">

                        <div
                            class="flex flex-wrap items-center justify-between gap-3 border-b border-gray-100 bg-white px-4 py-4 sm:px-6">

                            <div class="flex flex-wrap items-center gap-x-7 gap-y-2">

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Order ID
                                    </p>

                                    <h3 class="mt-1 text-sm font-bold text-gray-900">
                                        {{ order.name }}
                                    </h3>
                                </div>

                                <div class="hidden h-9 w-px bg-gray-200 sm:block"></div>

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Placed on
                                    </p>

                                    <p class="mt-1 text-sm font-medium text-gray-800">
                                        {{ formatDateTime(order.creation) }}
                                    </p>
                                </div>

                            </div>

                            <span :class="[
                                'inline-flex rounded-lg px-3.5 py-1.5 text-xs font-bold',
                                statusClass(order.order_status)
                            ]">
                                {{ order.order_status || 'Pending' }}
                            </span>

                        </div>

                        <div
                            class="grid grid-cols-1 gap-5 p-4 sm:p-6 lg:grid-cols-[minmax(0,1fr)_260px] lg:items-center">

                            <div class="space-y-4">

                                <div v-for="(item, index) in (order.items || [])" :key="item.name || index"
                                    class="flex min-w-0 items-center gap-4">

                                    <div
                                        class="flex h-24 w-24 shrink-0 items-center justify-center overflow-hidden rounded-xl bg-gray-50 p-2 sm:h-28 sm:w-28">

                                        <img v-if="item.product_image" :src="item.product_image"
                                            :alt="item.product_name || 'Product image'"
                                            class="h-full w-full object-contain" />

                                        <i v-else class="fas fa-image text-3xl text-gray-300"></i>

                                    </div>

                                    <div class="min-w-0 flex-1">

                                        <h4 class="break-words text-sm font-bold text-gray-900 sm:text-base">
                                            {{ item.product_name || item.product || 'Product' }}
                                        </h4>

                                        <p class="mt-1 text-xs text-gray-500 sm:text-sm">
                                            Quantity: {{ item.quantity || 1 }}
                                        </p>

                                        <p class="mt-2 text-base font-bold text-gray-900">
                                            {{ formatPrice(item.amount || (Number(item.selling_price || 0) *
                                            Number(item.quantity || 1))) }}
                                        </p>

                                    </div>

                                </div>

                                <p v-if="!order.items || order.items.length === 0" class="text-sm text-gray-500">
                                    Product information is not available for this order.
                                </p>

                            </div>

                            <div
                                class="flex flex-col gap-4 border-t border-gray-100 pt-5 lg:min-h-28 lg:justify-center lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0">

                                <div class="flex items-center gap-3">

                                    <div :class="[
                                        'flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-white',
                                        String(order.order_status || '').toLowerCase() === 'delivered' ? 'bg-green-600' :
                                            String(order.order_status || '').toLowerCase() === 'cancelled' ? 'bg-red-600' :
                                                String(order.order_status || '').toLowerCase() === 'shipped' ? 'bg-blue-600' : 'bg-amber-500'
                                    ]">
                                        <i :class="statusIcon(order.order_status)"></i>
                                    </div>

                                    <div>
                                        <p class="text-sm font-bold text-gray-900">
                                            {{ order.order_status || 'Pending' }}
                                        </p>

                                        <p class="mt-1 text-xs leading-5 text-gray-500">
                                            {{ statusMessage(order.order_status) }}
                                        </p>
                                    </div>

                                </div>

                                <button type="button" @click="toggleOrder(order.name)"
                                    class="w-full rounded-lg border border-[#82103c] px-4 py-2.5 text-sm font-bold text-[#82103c] transition hover:bg-[#82103c] hover:text-white">
                                    {{ expandedOrder === order.name ? 'Hide Details' : 'View Details' }}

                                    <i :class="[
                                        'fas ml-2',
                                        expandedOrder === order.name ? 'fa-chevron-up' : 'fa-chevron-down'
                                    ]"></i>
                                </button>

                            </div>

                        </div>

                        <div v-if="expandedOrder === order.name"
                            class="border-t border-gray-100 bg-gray-50 px-4 py-5 sm:px-6">

                            <h4 class="mb-4 text-base font-bold text-gray-900">
                                Order Details
                            </h4>

                            <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Customer Name
                                    </p>

                                    <p class="mt-1 break-words text-sm font-semibold text-gray-800">
                                        {{ order.customer_name || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Phone
                                    </p>

                                    <p class="mt-1 text-sm font-semibold text-gray-800">
                                        {{ order.phone || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Email
                                    </p>

                                    <p class="mt-1 break-all text-sm font-semibold text-gray-800">
                                        {{ order.email || order.customer || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Payment Method
                                    </p>

                                    <p class="mt-1 text-sm font-semibold text-gray-800">
                                        {{ order.payment_method || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">
                                        Payment Status
                                    </p>

                                    <p class="mt-1 text-sm font-semibold text-gray-800">
                                        {{ order.payment_status || 'Not available' }}
                                    </p>
                                </div>

                                <div class="sm:col-span-2 lg:col-span-1">
                                    <p class="text-xs text-gray-500">
                                        Delivery Address
                                    </p>

                                    <p class="mt-1 text-sm font-semibold leading-5 text-gray-800">
                                        {{ [order.address, order.city, order.state,
                                        order.pincode].filter(Boolean).join(', ') || 'Not available' }}
                                    </p>
                                </div>

                            </div>

                            <div class="mt-5 ml-auto max-w-sm space-y-2 border-t border-gray-200 pt-4 text-sm">

                                <div class="flex justify-between gap-4">
                                    <span class="text-gray-500">
                                        Subtotal
                                    </span>

                                    <span class="font-medium text-gray-800">
                                        {{ formatPrice(order.subtotal) }}
                                    </span>
                                </div>

                                <div class="flex justify-between gap-4">
                                    <span class="text-gray-500">
                                        Delivery Charge
                                    </span>

                                    <span class="font-medium text-gray-800">
                                        {{ formatPrice(order.delivery_charge) }}
                                    </span>
                                </div>

                                <div class="flex justify-between gap-4 border-t border-gray-200 pt-3">
                                    <span class="font-bold text-gray-900">
                                        Total Amount
                                    </span>

                                    <span class="font-bold text-[#82103c]">
                                        {{ formatPrice(order.grand_total) }}
                                    </span>
                                </div>

                            </div>

                        </div>

                    </article>

                </div>

            </template>

        </div>
    </main>
</template>