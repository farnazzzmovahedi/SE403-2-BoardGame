<template>
  <div v-if="form?.session">
    <div class="mb-6 p-4 bg-gray-50 rounded-lg">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <strong>شماره میز:</strong> {{ toPersianDigits(form.session.table_number) }}
        </div>
        <div>
          <strong>تاریخ شروع:</strong> {{ toPersianDigits(form.session.start_date) }}
        </div>
        <div>
          <strong>زمان شروع:</strong> {{ toPersianDigits(form.session.start_time) }}
        </div>
      </div>
    </div>

    <el-table
      :data="invoiceItems"
      border
      stripe
      class="w-full mb-4"
      v-if="invoiceItems.length"
    >
      <el-table-column 
        prop="customer_name" 
        label="نام" 
        min-width="150" 
      />
      <el-table-column 
        prop="join_time" 
        label="زمان شروع" 
        min-width="150"
      >
        <template #default="{ row }">
          {{ formatTime(row.join_time) }}
        </template>
      </el-table-column>
      <el-table-column 
      prop="leave_time" 
      label="زمان پایان" 
      min-width="150">
        <template #default="{ row }">
          {{ formatTime(row.leave_time) }}
        </template>
      </el-table-column>
      <el-table-column
        prop="duration_hours"
        label="مدت زمان (ساعت)"
        min-width="150"
      >
        <template #default="{ row }">
          {{ toPersianDigits(row.duration_hours.toFixed(2)) }}
        </template>
      </el-table-column>
      <el-table-column
        prop="amount"
        label="مبلغ (تومان)"
        min-width="150"
      >
        <template #default="{ row }">
          {{ formatNumber(row.amount) }}
        </template>
      </el-table-column>
      <el-table-column
        prop="discounted_amount"
        label="مبلغ با تخفیف (تومان)"
        min-width="150"
      >
        <template #default="{ row }">
          {{ formatNumber(row.discounted_amount) }}
        </template>
      </el-table-column>
    </el-table>

    <div v-if="!isPrinting" class="flex items-center gap-2 mb-4">
      <label for="discountInput" class="font-bold">تخفیف (%):</label>
      <el-input
        id="discountInput"
        v-model="discountInput"
        placeholder=" "
        type="text"
        maxlength="3"
        style="width: 100px"
        @keypress="validateDiscountInput"
        autocomplete="off"
        :disabled="loading"
      />
      <el-button
        type="primary"
        @click="applyDiscount"
        :loading="loading"
        :disabled="loading"
      >
        اعمال
      </el-button>
    </div>

    <div v-else class="mb-4">
      <strong>تخفیف (%):</strong> {{ toPersianDigits(discountInput || '0') }}
    </div>

    <div class="totals">
      <div class="total flex justify-end gap-2">
        <span>{{ formatNumber(invoiceData?.hourly_rate || 0) }}</span>
        <span>:(تومان) نرخ ساعتی</span>
      </div>
      <div class="total flex justify-end gap-2">
        <span>{{ formatNumber(invoiceData?.total_amount || 0) }}</span>
        <span>:(تومان) مجموع</span>
      </div>
      <div class="total flex justify-end gap-2">
        <span>{{ formatNumber(invoiceData?.discounted_total_amount || 0) }}</span>
        <span>:(تومان) مجموع با تخفیف</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import type { InvoiceResponse } from '~/types/api'

const props = defineProps({
  form: {
    type: Object,
    required: true,
  },
  invoiceData: {
    type: Object as () => InvoiceResponse | null,
    required: true,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  isPrinting: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:discount'])

const discountInput = ref('')

const invoiceItems = computed(() => {
  return props.invoiceData?.details?.items || []
})

function validateDiscountInput(event: KeyboardEvent) {
  const allowedKeys = ['Backspace', 'ArrowLeft', 'ArrowRight', 'Tab']
  if (allowedKeys.includes(event.key)) return
  if (!/^[0-9]$/.test(event.key)) event.preventDefault()
}

function formatNumber(value: number) {
  const numStr = Math.floor(value).toString()
  const parts = numStr.split(/(?=(?:\d{3})+(?!\d))/)
  return toPersianDigits(parts.join(','))
}

function formatTime(dateTimeStr: string): string {
  const toPersianDigits = (str: string) => str.replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[parseInt(d)])
  const str = dateTimeStr[11]+ dateTimeStr[12] + ":" + dateTimeStr[14] + dateTimeStr[15] 
  return toPersianDigits(str)
}

function toPersianDigits(num: number | string) {
  return num.toString().replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[parseInt(d)])
}

function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}/${month}/${day}`
}

async function applyDiscount() {
  if (!props.form?.session?.id) {
    ElMessage.warning('شناسه سشن در دسترس نیست')
    return
  }

  const discountPercentNum = Number(discountInput.value)
  if (isNaN(discountPercentNum) || discountPercentNum < 0 || discountPercentNum > 100) {
    ElMessage.warning('لطفاً درصد تخفیف معتبر (0 تا 100) وارد کنید.')
    return
  }

  emit('update:discount', discountPercentNum)
}
</script>

<style scoped>
.totals {
  width: 100%;
  text-align: right;
  direction: rtl;
}

.total {
  font-weight: bold;
  font-size: 1.125rem;
  margin-bottom: 0.5rem;
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
}
</style> 