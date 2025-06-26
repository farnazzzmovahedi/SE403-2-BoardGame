<template>
  <el-card class="pl-4 !w-full" style="border-radius: 30px; box-shadow: 10px 10px 10px rgba(0, 0, 0, 0.04)">
    <div class="flex flex-col gap-2">
      <!-- Title -->
      <div class="flex items-center gap-2 text-gray-600">
          <Icon name="material-symbols-light:credit-card-clock-rounded" class="w-[30px] h-[30px]" />
          <h1 class="text-xl font-semibold">تعرفه ساعتی</h1>
      </div>
      <!-- Rate and Button Row -->
      <div class="flex items-center justify-between gap-2">
        <div v-if="!isEditing" class="text-xl text-gray-600">
          {{ hourlyRate.toLocaleString('fa-IR') }} تومان
        </div>
        <el-input
          v-else
          v-model.number="editedRate"
          :disabled="loading"
          @keyup.enter="saveRate"
          placeholder="مبلغ را وارد کنید"
          class="w-1/3"
        />

        <el-button
          type="primary"
          :loading="loading"
          :disabled="loading"
          @click="toggleEdit"
          class="w-1/3"
        >
          {{ isEditing ? 'ذخیره' : 'ویرایش' }}
        </el-button>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuth } from '@/composables/useAuth'
import { useRuntimeConfig } from "#imports";


const hourlyRate = ref(0)
const editedRate = ref(0)
const isEditing = ref(false)
const loading = ref(false)

const { accessToken } = useAuth()
const config = useRuntimeConfig();
const apiBase = config.public.apiBase;

async function fetchHourlyRate() {
  if (!accessToken.value) return
  loading.value = true
  try {
    const res = await fetch(`${apiBase}me/`, {
      headers: {
        Authorization: `Bearer ${accessToken.value}`,
        Accept: 'application/json',
      },
    })
    if (!res.ok) throw new Error('خطا در دریافت اطلاعات کافه')
    const data = await res.json()
    hourlyRate.value = data.cafe?.hourly_rate ?? 0
    editedRate.value = hourlyRate.value
  } catch (e) {
    console.error(e)
    ElMessage.error('خطا در دریافت اطلاعات کافه')
  } finally {
    loading.value = false
  }
}

// Ensure fetch triggers once token is ready
onMounted(() => {
  if (accessToken.value) {
    fetchHourlyRate()
  } else {
    const stop = watch(accessToken, (val) => {
      if (val) {
        fetchHourlyRate()
        stop()
      }
    })
  }
})

async function saveRate() {
  if (editedRate.value <= 0) {
    ElMessage.warning('لطفاً مبلغ معتبری وارد کنید')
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

    hourlyRate.value = editedRate.value
    isEditing.value = false
    ElMessage.success('تعرفه با موفقیت ذخیره شد')
  } catch (e: any) {
    console.error(e)
    ElMessage.error(e.message || 'خطایی رخ داد')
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
</script>
