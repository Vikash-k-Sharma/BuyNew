<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const loading = ref(true)
const saving = ref(false)
const error = ref('')
const editError = ref('')
const editing = ref(false)
const showLogoutConfirm = ref(false)
const profileImageInput = ref(null)
const selectedProfileImage = ref(null)
const profileImagePreview = ref('')
const profileImagePreviewUrl = ref('')
const user = ref({
    name: '',
    full_name: '',
    email: '',
    mobile_no: '',
    user_image: ''
})
const editForm = ref({
    full_name: '',
    mobile_no: ''
})
const menuItems = [
    { label: 'My Profile', icon: 'fas fa-user', path: '/profile' },
    { label: 'My Orders', icon: 'fas fa-box-open', path: '/my-orders' }
]
const getCsrfToken = () => document.querySelector('meta[name="csrf-token"]')?.content || window.frappe?.csrf_token || ''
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
            if (messages.length) return messages.join(', ')
        } catch (err) {
            console.error(err)
        }
    }
    if (typeof result?.message === 'string') {
        return result.message
    }
    return fallback
}
const openMenu = (item) => {
    router.push(item.path)
}
const getProfile = async () => {
    loading.value = true
    error.value = ''
    try {
        const response = await fetch('/api/method/buy_new.api.get_current_user_profile', {
            method: 'GET',
            credentials: 'same-origin',
            headers: { Accept: 'application/json' }
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            if ([401, 403].includes(response.status)) {
                await router.replace('/login')
                return
            }
            throw new Error(getApiErrorMessage(result, 'Unable to load profile.'))
        }
        if (!result.message || typeof result.message !== 'object') {
            throw new Error('Profile details not available.')
        }
        user.value = result.message
    } catch (err) {
        console.error('Profile Error:', err)
        error.value = err.message || 'Unable to load profile.'
    } finally {
        loading.value = false
    }
}
const clearProfileImagePreview = () => {
    if (profileImagePreviewUrl.value) {
        URL.revokeObjectURL(profileImagePreviewUrl.value)
        profileImagePreviewUrl.value = ''
    }
}
const openEdit = () => {
    editForm.value = {
        full_name: user.value.full_name || '',
        mobile_no: user.value.mobile_no || ''
    }
    clearProfileImagePreview()
    selectedProfileImage.value = null
    profileImagePreview.value = user.value.user_image || ''
    if (profileImageInput.value) {
        profileImageInput.value.value = ''
    }
    editError.value = ''
    editing.value = true
}
const chooseProfileImage = () => {
    profileImageInput.value?.click()
}
const handleProfileImageChange = (event) => {
    const file = event.target.files?.[0]
    if (!file) return
    const allowedTypes = ['image/jpeg', 'image/png', 'image/gif']
    if (!allowedTypes.includes(file.type)) {
        editError.value = 'Please choose a JPG, PNG or GIF image.'
        event.target.value = ''
        return
    }
    if (file.size > 5 * 1024 * 1024) {
        editError.value = 'Profile image must be 5 MB or smaller.'
        event.target.value = ''
        return
    }
    clearProfileImagePreview()
    selectedProfileImage.value = file
    profileImagePreviewUrl.value = URL.createObjectURL(file)
    profileImagePreview.value = profileImagePreviewUrl.value
    editError.value = ''
}
const closeEdit = () => {
    editing.value = false
    editError.value = ''
    selectedProfileImage.value = null
    profileImagePreview.value = ''
    clearProfileImagePreview()
    if (profileImageInput.value) {
        profileImageInput.value.value = ''
    }
}
const uploadSelectedProfileImage = async () => {
    const formData = new FormData()
    formData.append('file', selectedProfileImage.value)
    const response = await fetch('/api/method/buy_new.api.update_current_user_profile_image', {
        method: 'POST',
        credentials: 'same-origin',
        headers: {
            Accept: 'application/json',
            'X-Frappe-CSRF-Token': getCsrfToken()
        },
        body: formData
    })
    const result = await readApiResponse(response)
    if (!response.ok || result.exc || result.exception || !result.message?.user_image) {
        throw new Error(getApiErrorMessage(result, 'Unable to update profile photo.'))
    }
    return result.message.user_image
}
const saveProfile = async () => {
    if (!editForm.value.full_name.trim()) {
        editError.value = 'Please enter your full name.'
        return
    }
    if (!user.value.name) {
        editError.value = 'User information not available.'
        return
    }
    saving.value = true
    editError.value = ''
    let profileDetailsSaved = false
    try {
        const response = await fetch('/api/method/frappe.client.set_value', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': getCsrfToken()
            },
            body: JSON.stringify({
                doctype: 'User',
                name: user.value.name,
                fieldname: {
                    full_name: editForm.value.full_name.trim(),
                    mobile_no: editForm.value.mobile_no.trim()
                }
            })
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            throw new Error(getApiErrorMessage(result, 'Unable to update profile.'))
        }
        user.value = {
            ...user.value,
            full_name: editForm.value.full_name.trim(),
            mobile_no: editForm.value.mobile_no.trim()
        }
        profileDetailsSaved = true
        if (selectedProfileImage.value) {
            user.value.user_image = await uploadSelectedProfileImage()
        }
        window.dispatchEvent(new Event('buynew-profile-updated'))
        closeEdit()
    } catch (err) {
        console.error('Update Profile Error:', err)
        if (profileDetailsSaved) {
            window.dispatchEvent(new Event('buynew-profile-updated'))
        }
        editError.value = err.message || 'Unable to update profile.'
    } finally {
        saving.value = false
    }
}
const logout = async () => {
    error.value = ''
    try {
        const response = await fetch('/api/method/logout', {
            method: 'POST',
            credentials: 'same-origin',
            headers: {
                'X-Frappe-CSRF-Token': getCsrfToken()
            }
        })
        const result = await readApiResponse(response)
        if (!response.ok || result.exc || result.exception) {
            throw new Error(getApiErrorMessage(result, 'Logout failed.'))
        }
        window.dispatchEvent(new Event('buynew-auth-changed'))
        await router.replace('/home')
    } catch (err) {
        console.error('Logout Error:', err)
        error.value = err.message || 'Unable to logout.'
    }
}
const confirmLogout = async () => {
    showLogoutConfirm.value = false
    await logout()
}
onMounted(getProfile)
onUnmounted(() => {
    clearProfileImagePreview()
})
</script>
<template>
    <div class="min-h-screen bg-slate-50 px-3 py-5 sm:px-5 sm:py-8">
        <div class="mx-auto max-w-7xl">
            <div class="mb-7 flex items-center gap-4">
                <div class="flex h-12 w-12 items-center justify-center rounded-xl bg-pink-100">
                    <i class="fas fa-user text-2xl text-[#82103c]"></i>
                </div>
                <div>
                    <h1 class="text-2xl font-bold text-gray-900 sm:text-3xl"> My Profile </h1>
                    <p class="mt-1 text-sm text-gray-500"> Manage your BuyNew account information. </p>
                </div>
            </div>
            <div v-if="loading" class="rounded-2xl border bg-white p-12 text-center shadow-sm">
                <i class="fas fa-spinner fa-spin text-3xl text-[#82103c]"></i>
                <p class="mt-3 text-sm text-gray-500">Loading profile...</p>
            </div>
            <div v-else-if="error" class="rounded-2xl border border-red-200 bg-white p-8 text-center">
                <p class="text-sm text-red-600">{{ error }}</p>
                <button
                    @click="getProfile"
                    class="mt-4 rounded-lg bg-[#82103c] px-6 py-2.5 text-sm font-semibold text-white"
                >
                    Try Again
                </button>
            </div>
            <div
                v-else
                class="grid grid-cols-1 items-start gap-5 md:grid-cols-[210px_minmax(250px,310px)_minmax(0,1fr)]"
            >
                <!-- Sidebar -->
                <aside class="rounded-2xl border border-gray-100 bg-white p-3 shadow-sm">
                    <nav class="grid grid-cols-2 gap-2 md:flex md:flex-col">
                        <button
                            v-for="item in menuItems"
                            :key="item.label"
                            type="button"
                            @click="openMenu(item)"
                            :class="[
                                'flex min-w-0 items-center gap-3 rounded-lg px-3 py-3 text-left text-sm font-medium transition',
                                item.path === '/profile'
                                    ? 'bg-[#a7194d] text-white shadow-sm'
                                    : 'text-gray-700 hover:bg-gray-50'
                            ]"
                        >
                            <i :class="[item.icon, 'w-5 shrink-0 text-center text-lg']"></i>
                            <span class="truncate">{{ item.label }}</span>
                        </button>
                    </nav>
                    <div class="my-3 border-t border-gray-200"></div>
                    <button
                        type="button"
                        @click="showLogoutConfirm = true"
                        class="hidden w-full items-center gap-3 rounded-lg px-3 py-3 text-sm font-semibold text-red-600 hover:bg-red-50 md:flex"
                    >
                        <i class="fas fa-sign-out-alt w-5 text-center"></i>
                        Logout
                    </button>
                </aside>
                <!-- Profile Card -->
                <section class="overflow-hidden rounded-2xl border border-gray-100 bg-white shadow-sm">
                    <div class="relative h-32 bg-linear-to-br from-[#82103c] via-[#a7194d] to-[#58102d]">
                        <div class="absolute -left-10 -top-16 h-40 w-64 rounded-full bg-white/10"></div>
                        <div class="absolute -right-12 top-10 h-32 w-52 rounded-full bg-pink-300/10"></div>
                    </div>
                    <div class="relative px-4 pb-6 text-center">
                        <div class="-mt-16 flex justify-center">
                            <div
                                class="flex h-28 w-28 items-center justify-center overflow-hidden rounded-full border-4 border-white bg-pink-50 shadow-md"
                            >
                                <img
                                    v-if="user.user_image"
                                    :src="user.user_image"
                                    alt="Profile"
                                    class="h-full w-full object-cover"
                                />
                                <i v-else class="fas fa-user text-5xl text-[#82103c]"></i>
                            </div>
                        </div>
                        <h2 class="mt-3 wrap-break-word text-xl font-bold text-gray-900">
                            {{ user.full_name || user.name }}
                        </h2>
                        <p class="mt-1 break-all text-sm text-gray-500">
                            {{ user.email || user.name }}
                        </p>
                        <div
                            class="mt-4 inline-flex items-center gap-2 rounded-full bg-green-100 px-4 py-2 text-xs font-semibold text-green-800"
                        >
                            <span class="h-2.5 w-2.5 rounded-full bg-green-600"></span>
                            Active Account
                        </div>
                        <div class="mt-5">
                            <button
                                type="button"
                                @click="openEdit"
                                class="inline-flex w-full max-w-42.5 items-center justify-center gap-2 rounded-xl border border-[#a7194d] px-4 py-2.5 text-sm font-semibold text-[#82103c] hover:bg-pink-50"
                            >
                                <i class="fas fa-pen"></i>
                                Edit Profile
                            </button>
                        </div>
                    </div>
                </section>
                <!-- Personal Information -->
                <section class="min-w-0 rounded-2xl border border-gray-100 bg-white p-4 shadow-sm sm:p-6">
                    <div class="mb-6 flex flex-wrap items-center justify-between gap-3">
                        <div class="flex items-center gap-3">
                            <div class="flex h-10 w-10 items-center justify-center rounded-lg bg-pink-50">
                                <i class="fas fa-id-card text-xl text-[#82103c]"></i>
                            </div>
                            <h2 class="text-lg font-bold text-gray-900"> Personal Information </h2>
                        </div>
                        <button
                            type="button"
                            @click="openEdit"
                            class="rounded-xl bg-[#a7194d] px-4 py-2.5 text-sm font-semibold text-white hover:bg-[#82103c]"
                        >
                            <i class="fas fa-pen mr-2"></i>Edit
                        </button>
                    </div>
                    <div class="space-y-3">
                        <div
                            v-for="field in [
                                { label: 'Full Name', value: user.full_name, icon: 'fa-user' },
                                { label: 'Email Address', value: user.email || user.name, icon: 'fa-envelope' },
                                { label: 'Mobile Number', value: user.mobile_no, icon: 'fa-phone' }
                            ]"
                            :key="field.label"
                            class="grid grid-cols-1 gap-2 rounded-xl border border-gray-100 bg-gray-50 p-4 sm:grid-cols-[170px_minmax(0,1fr)] sm:items-center"
                        >
                            <div class="flex items-center gap-3">
                                <i :class="['fas', field.icon, 'w-5 text-center text-[#82103c]']"></i>
                                <span class="text-sm font-medium text-gray-700">{{ field.label }}</span>
                            </div>
                            <span class="break-all text-sm font-semibold text-gray-900">
                                {{ field.value || 'Not available' }}
                            </span>
                        </div>
                        <button
                            type="button"
                            @click="showLogoutConfirm = true"
                            class="flex w-full items-center justify-center gap-2 rounded-xl border border-red-200 px-4 py-3 text-sm font-semibold text-red-600 hover:bg-red-50 md:hidden"
                        >
                            <i class="fas fa-sign-out-alt"></i>
                            Logout
                        </button>
                    </div>
                </section>
            </div>
        </div>
        <!-- Edit Profile Modal -->
        <div
            v-if="editing"
            class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/50 p-4"
            @click.self="closeEdit"
        >
            <div class="w-full max-w-md rounded-2xl bg-white p-5 shadow-2xl sm:p-7">
                <div class="mb-6 flex items-center justify-between">
                    <h2 class="text-xl font-bold text-gray-900">Edit Profile</h2>
                    <button
                        type="button"
                        @click="closeEdit"
                        class="flex h-9 w-9 items-center justify-center rounded-full bg-gray-100"
                    >
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <form @submit.prevent="saveProfile" class="space-y-5">
                    <div>
                        <label class="mb-2 block text-sm font-semibold text-gray-700"> Profile Photo </label>
                        <div class="flex items-center gap-4">
                            <div
                                class="flex h-20 w-20 items-center justify-center overflow-hidden rounded-full border bg-pink-50"
                            >
                                <img
                                    v-if="profileImagePreview"
                                    :src="profileImagePreview"
                                    alt="Preview"
                                    class="h-full w-full object-cover"
                                />
                                <i v-else class="fas fa-user text-3xl text-[#82103c]"></i>
                            </div>
                            <div>
                                <input
                                    ref="profileImageInput"
                                    type="file"
                                    accept="image/jpeg,image/png,image/gif"
                                    class="sr-only"
                                    @change="handleProfileImageChange"
                                />
                                <button
                                    type="button"
                                    @click="chooseProfileImage"
                                    :disabled="saving"
                                    class="rounded-xl border border-[#a7194d] px-4 py-2.5 text-sm font-semibold text-[#82103c]"
                                >
                                    <i class="fas fa-camera mr-2"></i>
                                    Change Photo
                                </button>
                                <p class="mt-2 text-xs text-gray-500">JPG, PNG or GIF · Max 5 MB</p>
                            </div>
                        </div>
                    </div>
                    <div>
                        <label class="mb-2 block text-sm font-semibold text-gray-700">Full Name</label>
                        <input
                            v-model="editForm.full_name"
                            type="text"
                            required
                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-[#82103c]"
                        />
                    </div>
                    <div>
                        <label class="mb-2 block text-sm font-semibold text-gray-700">Email Address</label>
                        <input
                            :value="user.email || user.name"
                            type="email"
                            disabled
                            class="w-full rounded-xl border border-gray-200 bg-gray-100 px-4 py-3 text-sm text-gray-500"
                        />
                    </div>
                    <div>
                        <label class="mb-2 block text-sm font-semibold text-gray-700">Mobile Number</label>
                        <input
                            v-model="editForm.mobile_no"
                            type="tel"
                            maxlength="15"
                            class="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-[#82103c]"
                        />
                    </div>
                    <div v-if="editError" class="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
                        {{ editError }}
                    </div>
                    <div class="flex gap-3 pt-2">
                        <button
                            type="button"
                            @click="closeEdit"
                            class="flex-1 rounded-xl border px-4 py-3 text-sm font-semibold text-gray-700"
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            :disabled="saving"
                            class="flex-1 rounded-xl bg-[#82103c] px-4 py-3 text-sm font-semibold text-white disabled:opacity-60"
                        >
                            <i v-if="saving" class="fas fa-spinner fa-spin mr-2"></i>
                            {{ saving ? 'Saving...' : 'Save Changes' }}
                        </button>
                    </div>
                </form>
            </div>
        </div>
        <!-- Logout Confirmation -->
        <div
            v-if="showLogoutConfirm"
            class="fixed inset-0 z-60 flex items-center justify-center bg-black/50 p-4"
            @click.self="showLogoutConfirm = false"
        >
            <div class="w-full max-w-sm rounded-2xl bg-white p-6 text-center shadow-2xl">
                <div class="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-red-100">
                    <i class="fas fa-sign-out-alt text-2xl text-red-600"></i>
                </div>
                <h2 class="mt-4 text-xl font-bold text-gray-900">Confirm Logout</h2>
                <p class="mt-2 text-sm text-gray-500"> Are you sure you want to logout from your BuyNew account? </p>
                <div class="mt-6 flex gap-3">
                    <button
                        type="button"
                        @click="showLogoutConfirm = false"
                        class="flex-1 rounded-xl border px-4 py-3 text-sm font-semibold text-gray-700"
                    >
                        No
                    </button>
                    <button
                        type="button"
                        @click="confirmLogout"
                        class="flex-1 rounded-xl bg-[#82103c] px-4 py-3 text-sm font-semibold text-white"
                    >
                        Yes, Logout
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>
