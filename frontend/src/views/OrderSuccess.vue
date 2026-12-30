<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
const route = useRoute()
const router = useRouter()
const orderId = ref('')
const paymentStatus = ref('Pending')
const paymentMethod = ref('COD')
const total = ref(0)
const errorMessage = ref('')
onMounted(async () => {
    const requestedOrder = route.query.order
    const orderToken = route.query.token
    if (typeof requestedOrder !== 'string' || !requestedOrder) {
        errorMessage.value = 'Order details are unavailable. Please check My Orders.'
        return
    }
    try {
        const params = new URLSearchParams({ order_id: requestedOrder })
        if (typeof orderToken === 'string' && orderToken) {
            params.set('order_token', orderToken)
        }
        const response = await fetch(`/api/method/buy_new.api.get_order_success?${params.toString()}`, {
            credentials: 'same-origin',
            headers: { Accept: 'application/json' }
        })
        const result = await response.json()
        if (!response.ok || result.exc || result.exception || !result.message) {
            throw new Error('This order could not be verified. Please check My Orders.')
        }
        orderId.value = result.message.order_id
        paymentStatus.value = result.message.payment_status || 'Pending'
        paymentMethod.value = result.message.payment_method || 'COD'
        total.value = Number(result.message.grand_total || 0)
    } catch (error) {
        errorMessage.value = error.message || 'Unable to load order details.'
    }
})
const formatPrice = (price) =>
    new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 2
    }).format(price)
</script>
<template>
    <div class="flex min-h-screen items-center justify-center bg-gray-100 px-4 py-10">
        <div class="w-full max-w-lg rounded-2xl bg-white p-8 text-center shadow-sm">
            <div
                class="mx-auto mb-5 flex h-20 w-20 items-center justify-center rounded-full bg-green-100 text-4xl text-green-600"
            >
                ✓
            </div>
            <h1 class="text-2xl font-bold text-gray-900">
                {{ errorMessage ? 'Order Details Unavailable' : 'Order Placed Successfully!' }}
            </h1>
            <p v-if="!errorMessage" class="mt-2 text-gray-500"> Thank you for shopping with BuyNew. </p>
            <p v-if="errorMessage" class="mt-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
                {{ errorMessage }}
            </p>
            <div v-else class="my-7 rounded-xl bg-gray-50 p-5 text-left">
                <div class="flex justify-between gap-3 py-2 text-sm">
                    <span class="text-gray-500">Order ID</span>
                    <strong class="text-gray-900">{{ orderId }}</strong>
                </div>
                <div class="flex justify-between gap-3 py-2 text-sm">
                    <span class="text-gray-500">Payment Method</span>
                    <strong class="text-gray-900">{{ paymentMethod }}</strong>
                </div>
                <div class="flex justify-between gap-3 py-2 text-sm">
                    <span class="text-gray-500">Payment Status</span>
                    <strong :class="paymentStatus === 'Pending' ? 'text-amber-600' : 'text-green-600'">
                        {{ paymentStatus }}
                    </strong>
                </div>
                <div class="mt-3 flex justify-between border-t pt-4">
                    <span class="font-semibold text-gray-700">Total Paid / Payable</span>
                    <strong class="text-lg text-[#82103c]">
                        {{ formatPrice(total) }}
                    </strong>
                </div>
            </div>
            <p class="mb-5 text-xs text-gray-500"> Online payment status is simulated for demo purposes only. </p>
            <button
                @click="router.push('/products')"
                class="w-full rounded-lg bg-[#82103c] px-5 py-3 font-semibold text-white hover:bg-[#650d30]"
            >
                Continue Shopping
            </button>
        </div>
    </div>
</template>
