// composables/useTable.ts
import { ref } from 'vue'

const isModalOpen = ref(true)
const tableList = ref<{ number: string; capacity: number }[]>([])

const tableNumber = ref('')
const capacity = ref<number | null>(null)
const errorMessage = ref('')

function openTableModal() {
  tableNumber.value = ''
  capacity.value = null
  errorMessage.value = ''
  isModalOpen.value = true

}

function closeTableModal() {
  isModalOpen.value = false
}

function setTableList(tables: { number: string; capacity: number }[]) {
  tableList.value = tables
}

function saveTable() {
  if (!tableNumber.value) {
    errorMessage.value = 'شماره میز را وارد کنید'
    return false
  }

  if (tableList.value.some(t => t.number === tableNumber.value.trim())) {
    errorMessage.value = 'میزی با این شماره قبلاً ثبت شده است'
    return false
  }

  if (!capacity.value) {
    errorMessage.value = 'ظرفیت را انتخاب کنید'
    return false
  }

  tableList.value.push({
    number: tableNumber.value.trim(),
    capacity: capacity.value
  })

  closeTableModal()
  return true
}

export function useTable() {
  return {
    // state
    isModalOpen,
    tableList,
    tableNumber,
    capacity,
    errorMessage,

    // actions
    openTableModal,
    closeTableModal,
    saveTable,
    setTableList,
  }
}
