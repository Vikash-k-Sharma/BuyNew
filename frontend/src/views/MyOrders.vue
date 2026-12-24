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

const getCsrfToken = () => (
    document.querySelector('meta[name="csrf-token"]')?.content ||
    window.frappe?.csrf_token ||
    ''
)

const readApiResponse = async (response) => {
    try {
        return await response.json()
    } catch {
        return {}
    }
}

const getMyOrders = async () => {
    loading.value = true
    error.value = ''

    try {
        const response = await fetch(
            '/api/method/buy_new.api.get_my_orders',
            {
                method: 'GET',
                credentials: 'same-origin',
                headers: { Accept: 'application/json' }
            }
        )

        const result = await readApiResponse(response)

        if (!response.ok || result.exc || result.exception) {
            if ([401, 403].includes(response.status)) {
                await router.replace('/login')
                return
            }

            throw new Error(
                result.message || 'Unable to load your orders.'
            )
        }

        const data = result.message

        orders.value = Array.isArray(data)
            ? data
            : Array.isArray(data?.orders)
                ? data.orders
                : []

    } catch (err) {
        console.error('Orders Error:', err)
        error.value = err.message || 'Unable to load your orders.'
    } finally {
        loading.value = false
    }
}

const filteredOrders = computed(() => {
    return orders.value.filter(order => {
        const status = order.order_status || 'Pending'
        const query = search.value.toLowerCase().trim()

        const matchesStatus =
            selectedStatus.value === 'All' ||
            status.toLowerCase() === selectedStatus.value.toLowerCase()

        const matchesSearch =
            !query ||
            String(order.name || '').toLowerCase().includes(query) ||
            String(order.customer_name || '').toLowerCase().includes(query) ||
            (order.items || []).some(item =>
                String(item.product_name || '').toLowerCase().includes(query)
            )

        return matchesStatus && matchesSearch
    })
})

const formatPrice = (value) => {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 2
    }).format(Number(value || 0))
}

const formatDate = (date) => {
    if (!date) return 'Date not available'

    return new Date(date).toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric'
    })
}

const statusClass = (status) => {
    const value = String(status || 'Pending').toLowerCase()

    if (value === 'delivered') return 'bg-green-100 text-green-700'
    if (value === 'cancelled') return 'bg-red-100 text-red-700'
    if (value === 'shipped') return 'bg-blue-100 text-blue-700'
    if (value === 'processing') return 'bg-purple-100 text-purple-700'
    if (value === 'confirmed') return 'bg-cyan-100 text-cyan-700'

    return 'bg-yellow-100 text-yellow-700'
}

const toggleOrder = (orderName) => {
    expandedOrder.value =
        expandedOrder.value === orderName ? null : orderName
}

const goToProfile = () => {
    router.push('/profilepage')
}

onMounted(getMyOrders)
</script>

<template>
    <div class="min-h-screen bg-slate-50 px-3 py-5 sm:px-5 sm:py-8">
        <div class="mx-auto max-w-7xl">

            <!-- Page Heading -->
            <div class="mb-7 flex flex-wrap items-center justify-between gap-4">
                <div class="flex items-center gap-4">
                    <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-pink-100">
                        <i class="fas fa-box-open text-2xl text-[#82103c]"></i>
                    </div>

                    <div>
                        <h1 class="text-2xl font-bold text-gray-900 sm:text-3xl">
                            My Orders
                        </h1>
                        <p class="mt-1 text-sm text-gray-500">
                            Track and manage your BuyNew orders.
                        </p>
                    </div>
                </div>

                <button type="button" @click="goToProfile"
                    class="rounded-xl border border-gray-200 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-50">
                    <i class="fas fa-user mr-2"></i>
                    My Profile
                </button>
            </div>

            <!-- Loading -->
            <div v-if="loading" class="space-y-4">
                <div v-for="n in 3" :key="n" class="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
                    <SkeletonBlock class="mb-4 h-5 w-40 rounded" />
                    <SkeletonBlock class="h-24 w-full rounded-xl" />
                </div>
            </div>

            <!-- Error -->
            <div v-else-if="error" class="rounded-2xl border border-red-200 bg-white p-8 text-center">
                <i class="fas fa-exclamation-circle text-3xl text-red-500"></i>
                <p class="mt-3 text-sm text-red-600">{{ error }}</p>

                <button type="button" @click="getMyOrders"
                    class="mt-4 rounded-xl bg-[#82103c] px-6 py-2.5 text-sm font-semibold text-white">
                    Try Again
                </button>
            </div>

            <template v-else>
                <!-- Order Count -->
                <div class="mb-5 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
                    <p class="text-sm text-gray-500">Total Orders</p>
                    <h2 class="mt-1 text-3xl font-bold text-[#82103c]">
                        {{ orders.length }}
                    </h2>
                </div>

                <!-- Search and Filter -->
                <div class="mb-5 rounded-2xl border border-gray-100 bg-white p-4 shadow-sm">
                    <div class="flex flex-col gap-3 sm:flex-row">
                        <div class="relative flex-1">
                            <i class="fas fa-search absolute left-4 top-1/2 -translate-y-1/2 text-gray-400"></i>

                            <input v-model="search" type="search" placeholder="Search by order ID or product..."
                                class="w-full rounded-xl border border-gray-200 py-3 pl-11 pr-4 text-sm outline-none focus:border-[#82103c]" />
                        </div>

                        <select v-model="selectedStatus"
                            class="rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-[#82103c]">
                            <option v-for="status in statuses" :key="status" :value="status">
                                {{ status }} Orders
                            </option>
                        </select>
                    </div>
                </div>

                <!-- Empty Orders -->
                <div v-if="orders.length === 0"
                    class="rounded-2xl border border-gray-100 bg-white px-5 py-16 text-center shadow-sm">
                    <div class="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-pink-50">
                        <i class="fas fa-shopping-bag text-3xl text-[#82103c]"></i>
                    </div>

                    <h2 class="mt-5 text-xl font-bold text-gray-900">
                        No Orders Yet
                    </h2>

                    <p class="mt-2 text-sm text-gray-500">
                        You have not placed any orders yet.
                    </p>

                    <button type="button" @click="router.push('/products')"
                        class="mt-6 rounded-xl bg-[#82103c] px-6 py-3 text-sm font-semibold text-white hover:bg-[#6b0b30]">
                        Start Shopping
                    </button>
                </div>

                <!-- No Search Results -->
                <div v-else-if="filteredOrders.length === 0"
                    class="rounded-2xl border border-gray-100 bg-white p-10 text-center">
                    <i class="fas fa-search text-3xl text-gray-300"></i>
                    <h2 class="mt-3 font-semibold text-gray-800">
                        No matching orders found
                    </h2>
                    <p class="mt-1 text-sm text-gray-500">
                        Try another search or status filter.
                    </p>
                </div>

                <!-- Orders List -->
                <div v-else class="space-y-5">
                    <article v-for="order in filteredOrders" :key="order.name"
                        class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">

                        <!-- Order Header -->
                        <div
                            class="flex flex-wrap items-center justify-between gap-3 border-b border-gray-100 p-4 sm:p-5">
                            <div>
                                <p class="text-xs text-gray-500">Order ID</p>
                                <h3 class="mt-1 font-bold text-gray-900">
                                    {{ order.name }}
                                </h3>
                                <p class="mt-1 text-xs text-gray-500">
                                    Ordered on {{ formatDate(order.creation) }}
                                </p>
                            </div>

                            <div class="text-right">
                                <span :class="[
                                    'inline-flex rounded-full px-3 py-1.5 text-xs font-semibold',
                                    statusClass(order.order_status)
                                ]">
                                    {{ order.order_status || 'Pending' }}
                                </span>

                                <p class="mt-2 text-sm font-bold text-gray-900">
                                    {{ formatPrice(order.grand_total) }}
                                </p>
                            </div>
                        </div>

                        <!-- Order Items -->
                        <div class="divide-y divide-gray-100">
                            <div v-for="(item, index) in (order.items || [])" :key="item.name || index"
                                class="flex gap-4 p-4 sm:p-5">

                                <div
                                    class="h-20 w-20 shrink-0 overflow-hidden rounded-xl border border-gray-100 bg-gray-50">
                                    <img v-if="item.product_image" :src="item.product_image" :alt="item.product_name"
                                        class="h-full w-full object-contain p-2" />

                                    <div v-else class="flex h-full items-center justify-center">
                                        <i class="fas fa-image text-2xl text-gray-300"></i>
                                    </div>
                                </div>

                                <div class="min-w-0 flex-1">
                                    <h4 class="break-words text-sm font-semibold text-gray-900">
                                        {{ item.product_name || 'Product' }}
                                    </h4>

                                    <p class="mt-1 text-xs text-gray-500">
                                        Quantity: {{ item.quantity || 1 }}
                                    </p>

                                    <p class="mt-2 text-sm font-bold text-[#82103c]">
                                        {{ formatPrice(item.amount || item.selling_price) }}
                                    </p>
                                </div>
                            </div>
                        </div>

                        <!-- Order Footer -->
                        <div
                            class="flex flex-wrap items-center justify-between gap-3 border-t border-gray-100 bg-gray-50 px-4 py-4 sm:px-5">
                            <div>
                                <p class="text-xs text-gray-500">Payment Status</p>
                                <p class="mt-1 text-sm font-semibold text-gray-800">
                                    {{ order.payment_status || 'Not Available' }}
                                </p>
                            </div>

                            <button type="button" @click="toggleOrder(order.name)"
                                class="rounded-xl border border-[#82103c] px-4 py-2.5 text-sm font-semibold text-[#82103c] hover:bg-pink-50">
                                {{ expandedOrder === order.name ? 'Hide Details' : 'View Details' }}
                                <i :class="[
                                    'fas ml-2',
                                    expandedOrder === order.name ? 'fa-chevron-up' : 'fa-chevron-down'
                                ]"></i>
                            </button>
                        </div>

                        <!-- Expanded Details -->
                        <div v-if="expandedOrder === order.name" class="border-t border-gray-100 bg-white p-4 sm:p-5">

                            <h4 class="mb-4 font-bold text-gray-900">
                                Order Details
                            </h4>

                            <div class="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
                                <div>
                                    <p class="text-xs text-gray-500">Customer Name</p>
                                    <p class="mt-1 font-semibold text-gray-800">
                                        {{ order.customer_name || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">Phone</p>
                                    <p class="mt-1 font-semibold text-gray-800">
                                        {{ order.phone || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">Email</p>
                                    <p class="mt-1 break-all font-semibold text-gray-800">
                                        {{ order.email || 'Not available' }}
                                    </p>
                                </div>

                                <div>
                                    <p class="text-xs text-gray-500">Payment Method</p>
                                    <p class="mt-1 font-semibold text-gray-800">
                                        {{ order.payment_method || 'Not available' }}
                                    </p>
                                </div>

                                <div class="sm:col-span-2">
                                    <p class="text-xs text-gray-500">Delivery Address</p>
                                    <p class="mt-1 font-semibold text-gray-800">
                                        {{ [
                                            order.address,
                                            order.city,
                                            order.state,
                                            order.pincode
                                        ].filter(Boolean).join(', ') || 'Not available' }}
                                    </p>
                                </div>
                            </div>

                            <div class="mt-5 space-y-2 border-t border-gray-100 pt-4 text-sm">
                                <div class="flex justify-between">
                                    <span class="text-gray-500">Subtotal</span>
                                    <span class="font-medium">{{ formatPrice(order.subtotal) }}</span>
                                </div>

                                <div class="flex justify-between">
                                    <span class="text-gray-500">Delivery Charge</span>
                                    <span class="font-medium">{{ formatPrice(order.delivery_charge) }}</span>
                                </div>

                                <div class="flex justify-between border-t pt-3">
                                    <span class="font-bold text-gray-900">Total</span>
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
    </div>
</template>
