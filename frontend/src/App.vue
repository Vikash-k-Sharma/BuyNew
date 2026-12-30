<script setup>
import { RouterView } from 'vue-router'
import Nav from './components/Nav.vue'
</script>
<template>
    <div class="min-h-screen bg-gray-50">
        <Nav />
        <main class="mx-auto max-w-7xl px-3 py-3 sm:px-6 sm:py-8">
            <RouterView />
        </main>
    </div>
</template>
