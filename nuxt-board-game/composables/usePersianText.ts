export function formatNumber(value: number) {
  const numStr = Math.floor(value).toString()
  const parts = numStr.split(/(?=(?:\d{3})+(?!\d))/)
  return toPersianDigits(parts.join(','))
}

export function formatTime(dateTimeStr: string): string {
  const toPersianDigits = (str: string) => str.replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[parseInt(d)])
  const str = dateTimeStr[11]+ dateTimeStr[12] + ":" + dateTimeStr[14] + dateTimeStr[15] 
  return toPersianDigits(str)
}

export function toPersianDigits(num: number | string) {
  return num.toString().replace(/\d/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[parseInt(d)])
}

export function formatDate(dateStr: string) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}/${month}/${day}`
}