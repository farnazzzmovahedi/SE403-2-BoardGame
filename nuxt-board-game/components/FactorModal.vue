<template>
  <el-dialog
    v-model="model"
    title="فاکتور"
    width="80%"
    :close-on-click-modal="true"
    direction="rtl"
    class="!px-16"
  >
    <FactorContent
      :form="form"
      :invoice-data="invoiceData"
      :loading="loading"
      @update:discount="applyDiscount"
    />

    <template #footer>
      <el-button
        type="primary"
        @click="printInvoice"
        :loading="isPrinting"
      >
        چاپ فاکتور
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch, nextTick } from 'vue'
import { useAuth } from '@/composables/useAuth'
import { useFactor } from '@/composables/useFactor'
import { ElMessage } from 'element-plus'
import type { InvoiceResponse } from '~/types/api'
import FactorContent from './FactorContent.vue'

const props = defineProps({
  modelValue: Boolean,
  form: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['update:modelValue'])

const model = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
})

const loading = ref(false)
const invoiceData = ref<InvoiceResponse | null>(null)
const isPrinting = ref(false)

const { accessToken } = useAuth()
const { createFactor } = useFactor()

watch(
  () => props.modelValue,
  async (val) => {
    if (val) {
      // Reset the form when modal opens
      invoiceData.value = null

      // If we have session data, create a new factor with 0% discount
      if (props.form?.session?.id) {
        try {
          const factorData = {
            session_id: props.form.session.id,
            discount_percent: 0,
          }
          const data = await createFactor(factorData)
          invoiceData.value = data
        } catch (error) {
          console.error('Error creating factor:', error)
          ElMessage.error('خطا در ایجاد فاکتور')
        }
      }
    }
  },
  { immediate: true }
)

async function applyDiscount(discountPercent: number) {
  if (!props.form?.session?.id) {
    ElMessage.warning('شناسه سشن در دسترس نیست')
    return
  }

  loading.value = true
  try {
    const factorData = {
      session_id: props.form.session.id,
      discount_percent: discountPercent,
    }
    const data = await createFactor(factorData)
    invoiceData.value = data
    ElMessage.success('تخفیف با موفقیت اعمال شد')
  } catch (error) {
    console.error('Error applying discount:', error)
    ElMessage.error('خطا در اعمال تخفیف')
  } finally {
    loading.value = false
  }
}

async function printInvoice() {
  if (!invoiceData.value) {
    ElMessage.warning('اطلاعات فاکتور در دسترس نیست')
    return
  }

  isPrinting.value = true
  try {
    // Wait for the next tick to ensure all data is rendered
    await nextTick()
    
    // Create a new window for printing
    const printWindow = window.open('', '_blank')
    if (!printWindow) {
      throw new Error('پنجره چاپ باز نشد')
    }

    // Add the content to the new window
    printWindow.document.write(`
      <html dir="rtl">
        <head>
          <title>فاکتور</title>
          <style>
            @page {
              size: A4 portrait;
              margin: 1cm;
            }
            body {
              font-family: Arial, sans-serif;
              padding: 20px;
              direction: rtl;
              margin: 0;
              font-size: 12px;
            }
            .header {
              margin-bottom: 20px;
              padding: 10px;
              background-color: #f9fafb;
              border-radius: 8px;
              display: grid;
              grid-template-columns: repeat(3, 1fr);
              gap: 10px;
            }
            .header div {
              padding: 5px;
            }
            table {
              width: 100%;
              border-collapse: collapse;
              margin-bottom: 20px;
              font-size: 11px;
            }
            th, td {
              border: 1px solid #ddd;
              padding: 6px;
              text-align: right;
              white-space: nowrap;
            }
            th {
              background-color: #f5f5f5;
              font-weight: bold;
            }
            .total-section {
              margin-top: 20px;
              text-align: right;
              font-size: 12px;
            }
            .total-section div {
              margin-bottom: 5px;
              display: flex;
              justify-content: flex-end;
              gap: 10px;
            }
            .total-section strong {
              min-width: 120px;
            }
            @media print {
              body {
                padding: 0;
                width: 100%;
              }
              .no-print {
                display: none;
              }
              table {
                page-break-inside: avoid;
              }
              .total-section {
                page-break-inside: avoid;
              }
            }
          </style>
        </head>
        <body>
          <div class="header">
            <div><strong>شماره میز:</strong> ${toPersianDigits(props.form.session.table_number)}</div>
            <div><strong>تاریخ شروع:</strong> ${toPersianDigits(props.form.session.start_date)}</div>
            <div><strong>زمان شروع:</strong> ${toPersianDigits(props.form.session.start_time)}</div>
          </div>
          <table>
            <thead>
              <tr>
                <th>نام</th>
                <th>زمان شروع</th>
                <th>زمان پایان</th>
                <th>مدت زمان (ساعت)</th>
                <th>مبلغ (تومان)</th>
                <th>مبلغ با تخفیف (تومان)</th>
              </tr>
            </thead>
            <tbody>
              ${invoiceData.value.details?.items.map(item => `
                <tr>
                  <td>${item.customer_name}</td>
                  <td>${formatTime(item.join_time)}</td>
                  <td>${formatTime(item.leave_time)}</td>
                  <td>${toPersianDigits(item.duration_hours.toFixed(2))}</td>
                  <td>${formatNumber(item.amount)}</td>
                  <td>${formatNumber(item['discounted_amount'])}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
          <div class="total-section">
            <div><strong>نرخ ساعتی:</strong> ${formatNumber(invoiceData.value.hourly_rate)} تومان</div>
            <div><strong>مجموع:</strong> ${formatNumber(invoiceData.value.total_amount)} تومان</div>
            <div><strong>تخفیف (%):</strong> ${toPersianDigits(invoiceData.value.discount_percent)}</div>
            <div><strong>مجموع با تخفیف:</strong> ${formatNumber(invoiceData.value.discounted_total_amount)} تومان</div>
          </div>
        </body>
      </html>
    `)

    // Wait for resources to load
    printWindow.document.close()
    printWindow.focus()

    // Print after a short delay to ensure everything is loaded
    setTimeout(() => {
      printWindow.print()
      printWindow.close()
    }, 250)
  } catch (error) {
    console.error('Error printing invoice:', error)
    ElMessage.error('خطا در چاپ فاکتور')
  } finally {
    isPrinting.value = false
  }
}

// Helper functions for printing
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
  return date.toLocaleDateString('fa-IR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
}
</script>

<style scoped>
.el-dialog {
  direction: rtl;
  text-align: right;
}
</style>
