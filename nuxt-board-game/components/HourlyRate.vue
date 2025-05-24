<template>
  <div
    class="flex justify-between items-center bg-white shadow-sm rounded-2xl p-2 w-80"
    dir="rtl"
  >
    <!-- Title and Rate -->
    <div class="flex flex-col gap-1">
      <span class="text-sm text-gray-600">تعرفه ساعتی</span>
      <div v-if="!isEditing" class="text-xl font-bold text-gray-500">
        {{ hourlyRate.toLocaleString('fa-IR') }} تومان
      </div>
      <el-input
        v-else
        v-model.number="editedRate"
        size="small"
        class="w-32"
        @keyup.enter="saveRate"
        :disabled="loading"
        placeholder="مبلغ را وارد کنید"
      />
    </div>

    <!-- Button -->
    <div class="flex flex-col h-full w-[100px]">
      <el-button
        type="primary"
        @click="toggleEdit"
        :loading="loading"
        :disabled="loading"
      >
        {{ isEditing ? 'ذخیره' : 'ویرایش' }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuth } from '@/composables/useAuth' // adjust as needed

const hourlyRate = ref(0)
const editedRate = ref(0)
const isEditing = ref(false)
const loading = ref(false)

const { accessToken } = useAuth()

async function fetchHourlyRate() {
  if (!accessToken.value) return

  loading.value = true
  try {
    const res = await fetch('http://localhost:8000/api/me/', {
      headers: {
        Authorization: `Bearer ${accessToken.value}`,
        Accept: 'application/json',
      },
    })
    if (!res.ok) throw new Error('Failed to fetch cafe info')
    const data = await res.json()
    hourlyRate.value = data.cafe?.hourly_rate ?? 0
    editedRate.value = hourlyRate.value
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

async function saveRate() {
  if (editedRate.value <= 0) {
    alert('لطفاً مقدار معتبر وارد کنید')
    return
  }
  loading.value = true
  try {
    const res = await fetch('http://localhost:8000/api/update-hourly-rate/', {
      method: 'PUT',
      headers: {
        Authorization: `Bearer ${accessToken.value}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ hourly_rate: editedRate.value }),
    })
    if (!res.ok) {
      const errData = await res.json()
      throw new Error(errData.detail || 'خطا در به‌روزرسانی تعرفه')
    }
    // success
    hourlyRate.value = editedRate.value
    isEditing.value = false
  } catch (e) {
    alert(e.message)
  } finally {
    loading.value = false
  }
}

function toggleEdit() {
  if (isEditing.value) {
    saveRate()
  } else {
    editedRate.value = hourlyRate.value
    isEditing.value = true
  }
}

onMounted(fetchHourlyRate)
</script>
