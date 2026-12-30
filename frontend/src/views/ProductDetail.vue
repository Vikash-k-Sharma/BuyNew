<template>
    <div class="min-h-screen bg-gray-50 pb-24 sm:pb-0">
        <div
            v-if="loading"
            role="status"
            aria-label="Loading product details"
            class="mx-auto max-w-7xl px-3 py-5 sm:px-6"
        >
            <span class="sr-only">Loading product details...</span>
            <SkeletonBlock class="mb-5 h-4 w-56 max-w-full rounded" />
            <div class="grid gap-6 rounded-xl bg-white p-4 shadow-sm md:grid-cols-2 md:p-6" aria-hidden="true">
                <div class="space-y-3">
                    <SkeletonBlock class="h-75 w-full rounded-lg sm:h-112.5" />
                    <SkeletonBlock class="h-12 w-full rounded-lg" />
                </div>
                <div class="space-y-4">
                    <SkeletonBlock class="h-3 w-24 rounded" />
                    <SkeletonBlock class="h-7 w-4/5 max-w-full rounded" />
                    <SkeletonBlock class="h-3 w-40 max-w-full rounded" />
                    <div class="flex items-center gap-3 pt-3">
                        <SkeletonBlock class="h-9 w-32 rounded" />
                        <SkeletonBlock class="h-5 w-20 rounded" />
                    </div>
                    <SkeletonBlock class="h-4 w-28 rounded" />
                    <SkeletonBlock class="mt-5 h-px w-full rounded" />
                    <SkeletonBlock class="h-5 w-40 rounded" />
                    <div class="space-y-2">
                        <SkeletonBlock class="h-3 w-full rounded" />
                        <SkeletonBlock class="h-3 w-full rounded" />
                        <SkeletonBlock class="h-3 w-4/5 max-w-full rounded" />
                        <SkeletonBlock class="h-3 w-2/3 max-w-full rounded" />
                    </div>
                    <SkeletonBlock class="mt-5 h-20 w-full rounded-lg" />
                </div>
            </div>
        </div>
        <div v-else-if="error" class="py-20 text-center text-red-600">
            {{ error }}
            <button @click="getProduct" class="ml-2 font-semibold underline"> Try Again </button>
        </div>
        <div v-else-if="product" class="mx-auto max-w-7xl px-3 py-5 sm:px-6">
            <div class="mb-5 text-xs text-gray-500 sm:text-sm">
                <RouterLink to="/home" class="hover:text-[#82103c]">Home</RouterLink>
                /
                <RouterLink to="/products" class="hover:text-[#82103c]">Products</RouterLink>
                /
                <span class="text-gray-800">{{ product.products_name }}</span>
            </div>
            <div class="grid gap-6 rounded-xl bg-white p-4 shadow-sm md:grid-cols-2 md:p-6">
                <div class="flex flex-col gap-3">
                    <div
                        class="relative flex h-75 items-center justify-center overflow-hidden rounded-lg bg-gray-50 sm:h-112.5"
                    >
                        <div
                            v-if="product.product_image && !product.imageLoaded && !product.imageFailed"
                            class="absolute inset-0 animate-pulse bg-gray-200"
                            role="status"
                            aria-label="Loading product image"
                        >
                        </div>
                        <img
                            v-if="product.product_image && !product.imageFailed"
                            :src="product.product_image"
                            :alt="product.products_name"
                            :class="[
                                'h-full w-full object-contain p-4 transition-opacity duration-200',
                                product.imageLoaded ? 'opacity-100' : 'opacity-0'
                            ]"
                            @load="product.imageLoaded = true"
                            @error="product.imageFailed = true"
                        />
                        <i v-else class="fas fa-image text-6xl text-gray-300"></i>
                    </div>
                    <div
                        v-if="isOutOfStock(product)"
                        role="status"
                        class="flex items-center gap-2 rounded-lg border border-red-200 bg-red-50 px-5 py-3 font-semibold text-red-700"
                    >
                        <i class="fas fa-circle-exclamation"></i>
                        Out of Stock
                    </div>
                    <div
                        v-else-if="isCartLimitReached(product)"
                        role="status"
                        class="flex items-center gap-2 rounded-lg border border-amber-200 bg-amber-50 px-5 py-3 font-semibold text-amber-800"
                    >
                        <i class="fas fa-circle-check"></i>
                        Maximum quantity (10) in cart
                    </div>
                    <!-- Desktop Shopping Buttons -->
                    <div class="hidden grid-cols-2 gap-3 sm:grid">
                        <button
                            v-if="!inCart"
                            @click="addToCart(false)"
                            :disabled="adding || buying || isOutOfStock(product) || isCartLimitReached(product)"
                            class="flex items-center justify-center gap-2 rounded-lg bg-[#ff9f00] px-3 py-3 font-bold text-white transition hover:bg-[#e68f00] disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            <i :class="adding ? 'fas fa-spinner fa-spin' : 'fas fa-shopping-cart'"></i>
                            {{ adding ? 'Adding...' : 'Add to Cart' }}
                        </button>
                        <button
                            v-else
                            @click="removeFromCart"
                            :disabled="removing || adding || buying"
                            class="flex items-center justify-center gap-2 rounded-lg bg-red-600 px-3 py-3 font-bold text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            <i :class="removing ? 'fas fa-spinner fa-spin' : 'fas fa-trash'"></i>
                            {{ removing ? 'Removing...' : 'Remove from Cart' }}
                        </button>
                        <button
                            @click="addToCart(true)"
                            :disabled="adding || buying || isOutOfStock(product) || isCartLimitReached(product)"
                            class="flex items-center justify-center gap-2 rounded-lg bg-[#fb641b] px-3 py-3 font-bold text-white transition hover:bg-[#e85b16] disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            <i :class="buying ? 'fas fa-spinner fa-spin' : 'fas fa-bolt'"></i>
                            {{ buying ? 'Please wait...' : 'Buy Now' }}
                        </button>
                    </div>
                </div>
                <!-- Product Information -->
                <div class="flex flex-col">
                    <p class="text-sm text-gray-500">
                        {{ product.brand || 'No Brand' }}
                    </p>
                    <h1 class="mt-2 text-xl font-bold text-gray-900 sm:text-2xl">
                        {{ product.products_name }}
                    </h1>
                    <p class="mt-2 text-sm text-gray-500">
                        Product Code: {{ product.products_code || product.name }}
                    </p>
                    <div v-if="product.rating" class="mt-3">
                        <span class="rounded bg-green-600 px-2 py-1 text-sm font-semibold text-white">
                            {{ product.rating }} ★
                        </span>
                    </div>
                    <div class="mt-6 flex flex-wrap items-center gap-3">
                        <span class="text-3xl font-bold text-gray-900">
                            ₹{{ formatPrice(product.selling_price) }}
                        </span>
                        <span v-if="product.mrp" class="text-base text-gray-400 line-through">
                            ₹{{ formatPrice(product.mrp) }}
                        </span>
                    </div>
                    <p v-if="product.discount_percentage" class="mt-2 font-semibold text-green-600">
                        {{ product.discount_percentage }}% OFF
                    </p>
                    <p
                        class="mt-4 text-sm font-medium"
                        :class="isOutOfStock(product) ? 'text-red-600' : 'text-green-600'"
                    >
                        <i
                            :class="isOutOfStock(product) ? 'fas fa-circle-exclamation' : 'fas fa-circle-check'"
                            class="mr-1"
                        ></i>
                        {{
                            isOutOfStock(product)
                                ? 'Out of Stock'
                                : product.stock_status || 'Stock information unavailable'
                        }}
                    </p>
                    <p class="mt-1 text-sm text-gray-500"> Available Quantity: {{ product.stock_quantity ?? 0 }} </p>
                    <hr class="my-6 border-gray-200" />
                    <h2 class="mb-3 text-lg font-bold text-gray-800"> Product Description </h2>
                    <div
                        v-if="product.description"
                        class="product-description text-sm leading-7 text-gray-700"
                        v-html="cleanDescription(product.description)"
                    >
                    </div>
                    <p v-else class="text-sm text-gray-500"> No description available. </p>
                    <div v-if="product.short_description" class="mt-5 rounded-lg bg-gray-50 p-4">
                        <h3 class="mb-2 font-semibold text-gray-800"> Highlights </h3>
                        <p class="whitespace-pre-line text-sm leading-6 text-gray-600">
                            {{ product.short_description }}
                        </p>
                    </div>
                    <div v-if="product.category" class="mt-5 text-sm text-gray-600">
                        <strong>Category:</strong>
                        {{ product.category }}
                    </div>
                </div>
            </div>
            <div class="mt-5">
                <RouterLink
                    to="/products"
                    class="inline-flex items-center gap-2 font-semibold text-[#82103c] hover:underline"
                >
                    <i class="fas fa-arrow-left"></i>
                    Back to Products
                </RouterLink>
            </div>
        </div>
        <!-- Mobile Shopping Buttons -->
        <div
            v-if="product && !loading && !error"
            class="fixed inset-x-0 bottom-0 z-40 flex gap-3 border-t border-gray-200 bg-white px-3 py-3 pb-[calc(env(safe-area-inset-bottom)+12px)] shadow-[0_-4px_15px_rgba(0,0,0,0.08)] sm:hidden"
        >
            <button
                v-if="!inCart"
                @click="addToCart(false)"
                :disabled="adding || buying || isOutOfStock(product) || isCartLimitReached(product)"
                class="flex h-12 flex-1 items-center justify-center gap-2 rounded-md bg-[#ff9f00] text-sm font-bold text-white active:scale-95 disabled:opacity-50"
            >
                <i :class="adding ? 'fas fa-spinner fa-spin' : 'fas fa-shopping-cart'"></i>
                {{ adding ? 'Adding...' : 'Add to Cart' }}
            </button>
            <button
                v-else
                @click="removeFromCart"
                :disabled="removing || adding || buying"
                class="flex h-12 flex-1 items-center justify-center gap-2 rounded-md bg-red-600 text-sm font-bold text-white active:scale-95 disabled:opacity-50"
            >
                <i :class="removing ? 'fas fa-spinner fa-spin' : 'fas fa-trash'"></i>
                {{ removing ? 'Removing...' : 'Remove from Cart' }}
            </button>
            <button
                @click="addToCart(true)"
                :disabled="adding || buying || isOutOfStock(product) || isCartLimitReached(product)"
                class="flex h-12 flex-1 items-center justify-center gap-2 rounded-md bg-[#fb641b] text-sm font-bold text-white active:scale-95 disabled:opacity-50"
            >
                <i :class="buying ? 'fas fa-spinner fa-spin' : 'fas fa-bolt'"></i>
                {{ buying ? 'Please wait...' : 'Buy Now' }}
            </button>
        </div>
        <!-- Toast Notification -->
        <Transition
            enter-active-class="transition duration-300"
            enter-from-class="translate-y-4 opacity-0"
            enter-to-class="translate-y-0 opacity-100"
            leave-active-class="transition duration-200"
            leave-from-class="opacity-100"
            leave-to-class="opacity-0"
        >
            <div
                v-if="showToast"
                class="fixed bottom-24 right-5 z-50 rounded-xl px-5 py-4 text-sm font-medium text-white shadow-xl sm:bottom-5"
                :class="toastType === 'success' ? 'bg-gray-900' : 'bg-red-600'"
            >
                {{ toastMessage }}
            </div>
        </Transition>
    </div>
</template>
<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import DOMPurify from 'dompurify'
import SkeletonBlock from '../components/SkeletonBlock.vue'
const route = useRoute()
const router = useRouter()
const product = ref(null)
const loading = ref(true)
const error = ref('')
const adding = ref(false)
const buying = ref(false)
const inCart = ref(false)
const cartItemName = ref('')
const removing = ref(false)
const isOutOfStock = (item) =>
    Number(item?.stock_quantity) <= 0 ||
    String(item?.stock_status || '')
        .toLowerCase()
        .includes('out of stock')
const isCartLimitReached = (item) => Number(item?.cart_quantity || 0) >= 10
const showToast = ref(false)
const toastMessage = ref('')
const toastType = ref('success')
let toastTimer = null
const formatPrice = (price) => {
    return Number(price || 0).toLocaleString('en-IN')
}
const cleanDescription = (description) => {
    return DOMPurify.sanitize(description || '', {
        USE_PROFILES: { html: true }
    })
}
const notify = (message, type = 'success') => {
    toastMessage.value = message
    toastType.value = type
    showToast.value = true
    clearTimeout(toastTimer)
    toastTimer = setTimeout(() => {
        showToast.value = false
    }, 3000)
}
const getCsrfToken = () => {
    return document.querySelector('meta[name="csrf-token"]')?.content || window.frappe?.csrf_token || ''
}
const readResponse = async (response) => {
    try {
        return await response.json()
    } catch {
        return {}
    }
}
// Check whether product already exists in cart
const checkProductInCart = async () => {
    if (!product.value) return
    inCart.value = false
    cartItemName.value = ''
    product.value.cart_quantity = 0
    try {
        const response = await fetch('/api/method/buy_new.api.get_cart', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                Accept: 'application/json'
            }
        })
        const result = await readResponse(response)
        if (!response.ok || result.exc || result.exception || !Array.isArray(result.message)) {
            return
        }
        const cartItem = result.message.find((item) => item.product === product.value.name)
        if (cartItem) {
            inCart.value = true
            cartItemName.value = cartItem.name
            product.value.cart_quantity = Number(cartItem.quantity || 0)
        }
    } catch (err) {
        console.error('Check Cart Error:', err)
    }
}
// Fetch Product Details
const getProduct = async () => {
    loading.value = true
    error.value = ''
    product.value = null
    inCart.value = false
    cartItemName.value = ''
    try {
        const productId = route.params.id
        const response = await fetch(
            `/api/method/buy_new.api.get_product?product_name=${encodeURIComponent(productId)}`,
            {
                method: 'GET',
                credentials: 'same-origin',
                headers: {
                    Accept: 'application/json'
                }
            }
        )
        const result = await readResponse(response)
        if (!response.ok || result.exc || result.exception) {
            throw new Error(result._server_messages ? 'Unable to load product details.' : 'Product not found.')
        }
        product.value = result.message
        if (!product.value) {
            throw new Error('Product not found.')
        }
        product.value.imageLoaded = false
        product.value.imageFailed = false
        await checkProductInCart()
    } catch (err) {
        console.error('Product Detail Error:', err)
        error.value = err.message || 'Unable to load product.'
    } finally {
        loading.value = false
    }
}
// Add to Cart or Buy Now
const addToCart = async (buyNow = false) => {
    if (!product.value || adding.value || buying.value) return
    if (isOutOfStock(product.value)) {
        notify('Out of Stock', 'error')
        return
    }
    if (isCartLimitReached(product.value)) {
        notify('You can add up to 10 of this product', 'error')
        return
    }
    if (buyNow) {
        buying.value = true
    } else {
        adding.value = true
    }
    try {
        const sessionResponse = await fetch('/api/method/buy_new.api.get_session_user', {
            credentials: 'same-origin'
        })
        const sessionData = await readResponse(sessionResponse)
        if (!sessionResponse.ok || !sessionData.message || sessionData.message === 'Guest') {
            notify('Please login first!', 'error')
            await router.push('/login')
            return
        }
        const response = await fetch('/api/method/buy_new.api.add_to_cart', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                product: product.value.name
            })
        })
        const result = await readResponse(response)
        const cartResult = result.message || {}
        if (cartResult.limit_reached) {
            product.value.cart_quantity = Number(cartResult.quantity) || 10
            notify(cartResult.message || 'You can add up to 10 of this product', 'error')
            return
        }
        if (!response.ok || result.exc || result.exception || cartResult.success === false) {
            throw new Error(cartResult.message || result.exception || 'Unable to add product to cart.')
        }
        window.dispatchEvent(new Event('buynew-cart-updated'))
        if (buyNow) {
            await router.push('/checkout')
        } else {
            await checkProductInCart()
            notify('Product added to cart successfully!')
        }
    } catch (err) {
        console.error('Cart Error:', err)
        notify(err.message || 'Unable to add product!', 'error')
    } finally {
        adding.value = false
        buying.value = false
    }
}
// Remove Product From Cart
const removeFromCart = async () => {
    if (!cartItemName.value || removing.value) return
    removing.value = true
    try {
        const response = await fetch('/api/method/buy_new.api.remove_from_cart', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                cartItem: cartItemName.value
            })
        })
        const result = await readResponse(response)
        if (!response.ok || result.exc || result.exception) {
            throw new Error(result.message || 'Unable to remove product from cart')
        }
        inCart.value = false
        cartItemName.value = ''
        product.value.cart_quantity = 0
        window.dispatchEvent(new Event('buynew-cart-updated'))
        notify('Product removed from cart successfully!')
    } catch (err) {
        console.error('Remove Cart Error:', err)
        notify(err.message || 'Unable to remove product', 'error')
    } finally {
        removing.value = false
    }
}
// Load Product
onMounted(() => {
    getProduct()
})
// Update Product When Route Changes
watch(
    () => route.params.id,
    () => getProduct()
)
// Clear Timer
onUnmounted(() => {
    clearTimeout(toastTimer)
})
</script>
<style>
.product-description p {
    margin-bottom: 8px;
}
.product-description ul {
    list-style: disc;
    padding-left: 22px;
    margin-bottom: 10px;
}
.product-description ol {
    list-style: decimal;
    padding-left: 22px;
    margin-bottom: 10px;
}
.product-description img {
    max-width: 100%;
    height: auto;
}
.product-description strong,
.product-description b {
    font-weight: 700;
}
.product-description h1,
.product-description h2,
.product-description h3 {
    margin-bottom: 8px;
    font-weight: 700;
}
</style>
