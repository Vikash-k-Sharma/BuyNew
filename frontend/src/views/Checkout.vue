<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const loading = ref(true)
const placingOrder = ref(false)
const savingAddress = ref(false)
const errorMessage = ref('')
const addressError = ref('')
const cartItems = ref([])
const addressSaved = ref(false)
const editingAddress = ref(true)
const savedAddress = ref(null)
const form = ref({
    customer_name: '',
    phone: '',
    address: '',
    city: '',
    state: '',
    pincode: '',
    payment_method: 'COD'
})
const checkoutData = ref({
    subtotal: 0,
    delivery_charge: 0,
    grand_total: 0
})
const paymentMethods = [
    {
        value: 'COD',
        label: 'Cash on Delivery',
        description: 'Pay when your order arrives',
        icon: 'fas fa-money-bill-wave'
    },
    {
        value: 'UPI',
        label: 'UPI',
        description: 'Pay using UPI',
        icon: 'fas fa-mobile-alt'
    },
    {
        value: 'Card',
        label: 'Credit / Debit Card',
        description: 'Pay using your card',
        icon: 'far fa-credit-card'
    },
    {
        value: 'Net Banking',
        label: 'Net Banking',
        description: 'Pay using net banking',
        icon: 'fas fa-university'
    }
]
const subtotal = computed(() => {
    return Number(
        checkoutData.value.subtotal ||
            cartItems.value.reduce(
                (total, item) => total + Number(item.selling_price || 0) * Number(item.quantity || 0),
                0
            )
    )
})
const deliveryCharge = computed(() => {
    return Number(checkoutData.value.delivery_charge || 0)
})
const grandTotal = computed(() => {
    return Number(checkoutData.value.grand_total || subtotal.value + deliveryCharge.value)
})
const formatPrice = (price) => {
    return Number(price || 0).toLocaleString('en-IN', {
        maximumFractionDigits: 2
    })
}
const getCsrfToken = () => {
    return document.querySelector('meta[name="csrf-token"]')?.content || window.frappe?.csrf_token || ''
}
const readApiResponse = async (response) => {
    try {
        return await response.json()
    } catch {
        return {}
    }
}
const getApiErrorMessage = (result, fallback) => {
    if (result?._server_messages) {
        try {
            const messages = JSON.parse(result._server_messages)
                .map((message) => JSON.parse(message).message)
                .filter(Boolean)
            if (messages.length) {
                return messages.join(', ')
            }
        } catch (err) {
            console.error(err)
        }
    }
    if (typeof result?.message === 'string') {
        return result.message
    }
    if (typeof result?.message?.message === 'string') {
        return result.message.message
    }
    return fallback
}
const isLoginError = (response, result) => {
    const details = `${result?.exc_type || ''} ${result?.exception || ''} ${result?.message || ''}`
    return [401, 403].includes(response.status) || /PermissionError|Please login/i.test(details)
}
// Load checkout products and address
const loadCheckout = async () => {
    loading.value = true
    errorMessage.value = ''
    addressError.value = ''
    try {
        const response = await fetch('/api/method/buy_new.api.get_checkout_data', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                Accept: 'application/json'
            }
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            if (isLoginError(response, result)) {
                await router.replace('/login')
                return
            }
            throw new Error(getApiErrorMessage(result, 'Unable to load checkout.'))
        }
        const data = result.message || {}
        cartItems.value = Array.isArray(data.items) ? data.items : []
        checkoutData.value = {
            subtotal: Number(data.subtotal || 0),
            delivery_charge: Number(data.delivery_charge || 0),
            grand_total: Number(data.grand_total || 0)
        }
        if (!cartItems.value.length) {
            await router.replace('/cart')
            return
        }
        await loadSavedAddress()
    } catch (err) {
        console.error('Checkout Error:', err)
        errorMessage.value = err.message || 'Unable to load checkout.'
    } finally {
        loading.value = false
    }
}
// Load logged-in customer's saved address
const loadSavedAddress = async () => {
    try {
        const response = await fetch('/api/method/buy_new.api.get_my_address', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                Accept: 'application/json'
            }
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            if (isLoginError(response, result)) {
                await router.replace('/login')
                return
            }
            throw new Error(getApiErrorMessage(result, 'Unable to load saved address.'))
        }
        if (result.message && typeof result.message === 'object') {
            savedAddress.value = result.message
            form.value.customer_name = result.message.customer_name || ''
            form.value.phone = result.message.phone || ''
            form.value.address = result.message.address || ''
            form.value.city = result.message.city || ''
            form.value.state = result.message.state || ''
            form.value.pincode = result.message.pincode || ''
            addressSaved.value = true
            editingAddress.value = false
        } else {
            savedAddress.value = null
            addressSaved.value = false
            editingAddress.value = true
        }
    } catch (err) {
        console.error('Saved Address Error:', err)
        addressError.value = err.message || 'Unable to load saved address.'
        editingAddress.value = true
    }
}
// Open address editor
const editAddress = () => {
    addressError.value = ''
    if (savedAddress.value) {
        form.value.customer_name = savedAddress.value.customer_name || ''
        form.value.phone = savedAddress.value.phone || ''
        form.value.address = savedAddress.value.address || ''
        form.value.city = savedAddress.value.city || ''
        form.value.state = savedAddress.value.state || ''
        form.value.pincode = savedAddress.value.pincode || ''
    }
    editingAddress.value = true
}
// Cancel address editing
const cancelAddressEdit = () => {
    addressError.value = ''
    if (savedAddress.value) {
        form.value.customer_name = savedAddress.value.customer_name || ''
        form.value.phone = savedAddress.value.phone || ''
        form.value.address = savedAddress.value.address || ''
        form.value.city = savedAddress.value.city || ''
        form.value.state = savedAddress.value.state || ''
        form.value.pincode = savedAddress.value.pincode || ''
        editingAddress.value = false
    }
}
// Validate address
const validateAddress = () => {
    if (!form.value.customer_name.trim()) {
        addressError.value = 'Please enter your full name.'
        return false
    }
    if (!/^[0-9]{10}$/.test(form.value.phone.trim())) {
        addressError.value = 'Please enter a valid 10 digit mobile number.'
        return false
    }
    if (!form.value.address.trim()) {
        addressError.value = 'Please enter your full address.'
        return false
    }
    if (!form.value.city.trim()) {
        addressError.value = 'Please enter your city.'
        return false
    }
    if (!form.value.state.trim()) {
        addressError.value = 'Please enter your state.'
        return false
    }
    if (!/^[0-9]{6}$/.test(form.value.pincode.trim())) {
        addressError.value = 'Please enter a valid 6 digit pincode.'
        return false
    }
    addressError.value = ''
    return true
}
// Save or update address
const saveAddress = async () => {
    if (!validateAddress()) {
        return false
    }
    savingAddress.value = true
    addressError.value = ''
    try {
        const response = await fetch('/api/method/buy_new.api.save_my_address', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                customerName: form.value.customer_name.trim(),
                phone: form.value.phone.trim(),
                address: form.value.address.trim(),
                city: form.value.city.trim(),
                state: form.value.state.trim(),
                pincode: form.value.pincode.trim()
            })
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            if (isLoginError(response, result)) {
                await router.replace('/login')
                return false
            }
            throw new Error(getApiErrorMessage(result, 'Unable to save address.'))
        }
        if (!result.message?.success) {
            throw new Error(result.message?.message || 'Address could not be saved.')
        }
        savedAddress.value = result.message.address || {
            customer_name: form.value.customer_name.trim(),
            phone: form.value.phone.trim(),
            address: form.value.address.trim(),
            city: form.value.city.trim(),
            state: form.value.state.trim(),
            pincode: form.value.pincode.trim()
        }
        addressSaved.value = true
        editingAddress.value = false
        addressError.value = ''
        return true
    } catch (err) {
        console.error('Save Address Error:', err)
        addressError.value = err.message || 'Unable to save address.'
        return false
    } finally {
        savingAddress.value = false
    }
}
// Place order
const placeOrder = async () => {
    errorMessage.value = ''
    if (!cartItems.value.length) {
        errorMessage.value = 'Your cart is empty.'
        return
    }
    if (!validateAddress()) {
        editingAddress.value = true
        return
    }
    // Save the latest address before placing the order
    const addressResult = await saveAddress()
    if (!addressResult) {
        editingAddress.value = true
        return
    }
    placingOrder.value = true
    try {
        const response = await fetch('/api/method/buy_new.api.place_order', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                customerName: form.value.customer_name.trim(),
                phone: form.value.phone.trim(),
                address: form.value.address.trim(),
                city: form.value.city.trim(),
                state: form.value.state.trim(),
                pincode: form.value.pincode.trim(),
                paymentMethod: form.value.payment_method
            })
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            if (isLoginError(response, result)) {
                await router.replace('/login')
                return
            }
            throw new Error(getApiErrorMessage(result, 'Unable to place your order.'))
        }
        if (!result.message?.success || !result.message?.order_id) {
            throw new Error(result.message?.message || 'Order could not be placed.')
        }
        await router.replace({
            path: '/order-success',
            query: {
                order: result.message.order_id,
                token: result.message.order_token
            }
        })
    } catch (err) {
        console.error('Place Order Error:', err)
        errorMessage.value = err.message || 'Unable to place your order.'
    } finally {
        placingOrder.value = false
    }
}
onMounted(() => {
    loadCheckout()
})
</script>
<template>
    <div class="min-h-screen bg-gray-50 px-3 py-6 sm:px-5 sm:py-8">
        <div class="mx-auto max-w-7xl">
            <div class="mb-7">
                <h1 class="text-2xl font-bold text-gray-900 sm:text-3xl"> Checkout </h1>
                <p class="mt-1 text-sm text-gray-500"> Complete your order securely. </p>
            </div>
            <!-- Loading -->
            <div v-if="loading" class="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
                <div class="space-y-5">
                    <div class="animate-pulse rounded-2xl border border-gray-100 bg-white p-5">
                        <div class="mb-5 h-6 w-44 rounded bg-gray-200"></div>
                        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                            <div v-for="n in 6" :key="n" class="h-12 rounded-lg bg-gray-200"></div>
                        </div>
                    </div>
                    <div class="animate-pulse rounded-2xl border border-gray-100 bg-white p-5">
                        <div class="mb-5 h-6 w-40 rounded bg-gray-200"></div>
                        <div v-for="n in 4" :key="n" class="mb-3 h-16 rounded-lg bg-gray-200"></div>
                    </div>
                </div>
                <div class="animate-pulse rounded-2xl border border-gray-100 bg-white p-5">
                    <div class="mb-5 h-6 w-40 rounded bg-gray-200"></div>
                    <div v-for="n in 5" :key="n" class="mb-4 h-12 rounded-lg bg-gray-200"></div>
                </div>
            </div>
            <!-- Error -->
            <div
                v-else-if="errorMessage && !cartItems.length"
                class="rounded-2xl border border-red-100 bg-white p-8 text-center"
            >
                <i class="fas fa-exclamation-circle text-4xl text-red-500"></i>
                <p class="mt-3 text-sm text-red-600">
                    {{ errorMessage }}
                </p>
                <button
                    type="button"
                    @click="loadCheckout"
                    class="mt-5 rounded-xl bg-[#82103c] px-6 py-3 text-sm font-semibold text-white hover:bg-[#6b0b30]"
                >
                    Try Again
                </button>
            </div>
            <!-- Checkout -->
            <div v-else class="grid grid-cols-1 items-start gap-6 lg:grid-cols-[minmax(0,1fr)_360px]">
                <div class="space-y-6">
                    <!-- Delivery Address -->
                    <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
                        <div
                            class="flex flex-wrap items-center justify-between gap-3 border-b border-gray-100 px-4 py-4 sm:px-6"
                        >
                            <div class="flex items-center gap-3">
                                <div class="flex h-10 w-10 items-center justify-center rounded-xl bg-pink-50">
                                    <i class="fas fa-map-marker-alt text-lg text-[#82103c]"></i>
                                </div>
                                <div>
                                    <h2 class="text-lg font-bold text-gray-900"> Delivery Address </h2>
                                    <p class="text-xs text-gray-500"> Where should we deliver your order? </p>
                                </div>
                            </div>
                            <span
                                v-if="addressSaved && !editingAddress"
                                class="inline-flex items-center gap-1.5 rounded-full bg-green-50 px-3 py-1.5 text-xs font-semibold text-green-700"
                            >
                                <i class="fas fa-check-circle"></i>
                                Saved Address
                            </span>
                        </div>
                        <div class="p-4 sm:p-6">
                            <!-- Saved Address -->
                            <div
                                v-if="addressSaved && !editingAddress"
                                class="rounded-xl border border-gray-200 bg-gray-50 p-4"
                            >
                                <div class="flex flex-wrap items-start justify-between gap-3">
                                    <div class="flex items-center gap-3">
                                        <div
                                            class="flex h-10 w-10 items-center justify-center rounded-full bg-pink-100"
                                        >
                                            <i class="fas fa-user text-[#82103c]"></i>
                                        </div>
                                        <div>
                                            <h3 class="font-bold text-gray-900">
                                                {{ form.customer_name }}
                                            </h3>
                                            <p class="mt-0.5 text-sm text-gray-500">
                                                {{ form.phone }}
                                            </p>
                                        </div>
                                    </div>
                                    <button
                                        type="button"
                                        @click="editAddress"
                                        class="inline-flex items-center gap-2 rounded-lg border border-[#82103c] px-4 py-2 text-sm font-semibold text-[#82103c] transition hover:bg-pink-50"
                                    >
                                        <i class="fas fa-pen"></i>
                                        Edit Address
                                    </button>
                                </div>
                                <div class="mt-4 flex items-start gap-3 border-t border-gray-200 pt-4">
                                    <i class="fas fa-home mt-1 text-[#82103c]"></i>
                                    <p class="text-sm leading-6 text-gray-700">
                                        {{ form.address }}, {{ form.city }}, {{ form.state }} -
                                        {{ form.pincode }}
                                    </p>
                                </div>
                            </div>
                            <!-- Address Form -->
                            <form v-else @submit.prevent="saveAddress" class="space-y-4">
                                <div class="mb-2 flex flex-wrap items-center justify-between gap-2">
                                    <h3 class="font-semibold text-gray-900">
                                        {{ addressSaved ? 'Update Delivery Address' : 'Add Delivery Address' }}
                                    </h3>
                                    <button
                                        v-if="addressSaved"
                                        type="button"
                                        @click="cancelAddressEdit"
                                        class="text-sm font-semibold text-gray-500 hover:text-[#82103c]"
                                    >
                                        Cancel
                                    </button>
                                </div>
                                <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
                                    <!-- Full Name -->
                                    <div class="sm:col-span-2">
                                        <label class="mb-2 block text-sm font-semibold text-gray-700">
                                            Full Name
                                        </label>
                                        <input
                                            v-model="form.customer_name"
                                            type="text"
                                            required
                                            placeholder="Enter your full name"
                                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        />
                                    </div>
                                    <!-- Phone -->
                                    <div class="sm:col-span-2">
                                        <label class="mb-2 block text-sm font-semibold text-gray-700">
                                            Mobile Number
                                        </label>
                                        <input
                                            v-model="form.phone"
                                            type="tel"
                                            maxlength="10"
                                            inputmode="numeric"
                                            required
                                            placeholder="Enter 10 digit mobile number"
                                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        />
                                    </div>
                                    <!-- Address -->
                                    <div class="sm:col-span-2">
                                        <label class="mb-2 block text-sm font-semibold text-gray-700">
                                            Full Address
                                        </label>
                                        <textarea
                                            v-model="form.address"
                                            rows="3"
                                            required
                                            placeholder="House no, street, area, landmark..."
                                            class="w-full resize-none rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        ></textarea>
                                    </div>
                                    <!-- City -->
                                    <div>
                                        <label class="mb-2 block text-sm font-semibold text-gray-700"> City </label>
                                        <input
                                            v-model="form.city"
                                            type="text"
                                            required
                                            placeholder="Enter city"
                                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        />
                                    </div>
                                    <!-- State -->
                                    <div>
                                        <label class="mb-2 block text-sm font-semibold text-gray-700"> State </label>
                                        <input
                                            v-model="form.state"
                                            type="text"
                                            required
                                            placeholder="Enter state"
                                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        />
                                    </div>
                                    <!-- Pincode -->
                                    <div class="sm:col-span-2">
                                        <label class="mb-2 block text-sm font-semibold text-gray-700"> Pincode </label>
                                        <input
                                            v-model="form.pincode"
                                            type="text"
                                            maxlength="6"
                                            inputmode="numeric"
                                            required
                                            placeholder="Enter 6 digit pincode"
                                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none transition focus:border-[#82103c] focus:ring-2 focus:ring-pink-100"
                                        />
                                    </div>
                                </div>
                                <!-- Address Error -->
                                <div
                                    v-if="addressError"
                                    class="rounded-lg border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-600"
                                >
                                    <i class="fas fa-exclamation-circle mr-2"></i>
                                    {{ addressError }}
                                </div>
                                <!-- Save Address -->
                                <div class="flex flex-wrap gap-3 pt-2">
                                    <button
                                        type="submit"
                                        :disabled="savingAddress"
                                        class="inline-flex items-center justify-center gap-2 rounded-xl bg-[#82103c] px-6 py-3 text-sm font-semibold text-white transition hover:bg-[#6b0b30] disabled:cursor-not-allowed disabled:opacity-60"
                                    >
                                        <i v-if="savingAddress" class="fas fa-spinner fa-spin"></i>
                                        <i v-else class="fas fa-save"></i>
                                        {{
                                            savingAddress
                                                ? 'Saving...'
                                                : addressSaved
                                                ? 'Update Address'
                                                : 'Save Address'
                                        }}
                                    </button>
                                </div>
                            </form>
                        </div>
                    </section>
                    <!-- Payment Method -->
                    <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
                        <div class="flex items-center gap-3 border-b border-gray-100 px-4 py-4 sm:px-6">
                            <div class="flex h-10 w-10 items-center justify-center rounded-xl bg-pink-50">
                                <i class="fas fa-credit-card text-lg text-[#82103c]"></i>
                            </div>
                            <div>
                                <h2 class="text-lg font-bold text-gray-900"> Payment Method </h2>
                                <p class="text-xs text-gray-500"> Select your preferred payment method. </p>
                            </div>
                        </div>
                        <div class="space-y-3 p-4 sm:p-6">
                            <label
                                v-for="method in paymentMethods"
                                :key="method.value"
                                :class="[
                                    'flex cursor-pointer items-center gap-4 rounded-xl border p-4 transition',
                                    form.payment_method === method.value
                                        ? 'border-[#82103c] bg-pink-50'
                                        : 'border-gray-200 hover:border-gray-300'
                                ]"
                            >
                                <input
                                    v-model="form.payment_method"
                                    type="radio"
                                    :value="method.value"
                                    class="h-4 w-4 accent-[#82103c]"
                                />
                                <div
                                    class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-white shadow-sm"
                                >
                                    <i :class="[method.icon, 'text-lg text-[#82103c]']"></i>
                                </div>
                                <div class="min-w-0 flex-1">
                                    <p class="text-sm font-semibold text-gray-900">
                                        {{ method.label }}
                                    </p>
                                    <p class="mt-0.5 text-xs text-gray-500">
                                        {{ method.description }}
                                    </p>
                                </div>
                                <i
                                    v-if="form.payment_method === method.value"
                                    class="fas fa-check-circle text-lg text-[#82103c]"
                                ></i>
                            </label>
                        </div>
                    </section>
                </div>
                <!-- Order Summary -->
                <aside class="h-fit overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
                    <div class="flex items-center gap-3 border-b border-gray-100 px-5 py-4">
                        <div class="flex h-10 w-10 items-center justify-center rounded-xl bg-pink-50">
                            <i class="fas fa-shopping-bag text-lg text-[#82103c]"></i>
                        </div>
                        <div>
                            <h2 class="text-lg font-bold text-gray-900"> Order Summary </h2>
                            <p class="text-xs text-gray-500"> {{ cartItems.length }} item(s) in your order </p>
                        </div>
                    </div>
                    <div class="max-h-90 space-y-4 overflow-y-auto p-5">
                        <div v-for="item in cartItems" :key="item.cart_item" class="flex items-start gap-3">
                            <div
                                class="flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-lg border border-gray-100 bg-gray-50"
                            >
                                <img
                                    v-if="item.product_image"
                                    :src="item.product_image"
                                    :alt="item.product_name"
                                    class="h-full w-full object-contain"
                                />
                                <i v-else class="fas fa-image text-2xl text-gray-300"></i>
                            </div>
                            <div class="min-w-0 flex-1">
                                <h3 class="line-clamp-2 text-sm font-semibold text-gray-800">
                                    {{ item.product_name }}
                                </h3>
                                <p class="mt-1 text-xs text-gray-500"> Qty: {{ item.quantity }} </p>
                                <p class="mt-1 text-sm font-bold text-gray-900">
                                    ₹{{ formatPrice(item.amount ?? item.selling_price * item.quantity) }}
                                </p>
                            </div>
                        </div>
                    </div>
                    <div class="space-y-3 border-t border-gray-100 p-5">
                        <div class="flex items-center justify-between text-sm">
                            <span class="text-gray-600">Subtotal</span>
                            <span class="font-semibold text-gray-900"> ₹{{ formatPrice(subtotal) }} </span>
                        </div>
                        <div class="flex items-center justify-between text-sm">
                            <span class="text-gray-600">Delivery Charge</span>
                            <span class="font-semibold text-gray-900">
                                <span v-if="deliveryCharge === 0" class="text-green-600"> FREE </span>
                                <span v-else> ₹{{ formatPrice(deliveryCharge) }} </span>
                            </span>
                        </div>
                        <div class="border-t border-dashed border-gray-200 pt-3">
                            <div class="flex items-center justify-between">
                                <span class="font-bold text-gray-900"> Total Amount </span>
                                <span class="text-xl font-bold text-[#82103c]"> ₹{{ formatPrice(grandTotal) }} </span>
                            </div>
                        </div>
                        <p
                            v-if="errorMessage"
                            class="rounded-lg border border-red-100 bg-red-50 p-3 text-sm text-red-600"
                        >
                            {{ errorMessage }}
                        </p>
                        <button
                            type="button"
                            @click="placeOrder"
                            :disabled="placingOrder || savingAddress || !cartItems.length"
                            class="flex w-full items-center justify-center gap-2 rounded-xl bg-[#82103c] px-5 py-3.5 text-sm font-bold text-white transition hover:bg-[#6b0b30] disabled:cursor-not-allowed disabled:opacity-60"
                        >
                            <i v-if="placingOrder" class="fas fa-spinner fa-spin"></i>
                            <i v-else class="fas fa-lock"></i>
                            {{ placingOrder ? 'Placing Order...' : 'Place Order' }}
                        </button>
                        <p class="text-center text-xs text-gray-400">
                            <i class="fas fa-shield-alt mr-1 text-green-600"></i>
                            Your delivery details are protected.
                        </p>
                    </div>
                </aside>
            </div>
        </div>
    </div>
</template>
