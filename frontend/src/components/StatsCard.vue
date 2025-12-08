<script setup>
import { defineProps } from 'vue'
import { Line } from 'vue-chartjs'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Filler } from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler)

defineProps({
  title: String,
  value: [String, Number],
  trendData: {
    type: Array,
    default: () => [12, 19, 8, 15, 20, 18, 14],
  },
})

const getChartConfig = (trendData) => {
  return {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        data: trendData,
        borderColor: '#1a1a1a',
        backgroundColor: 'rgba(26, 26, 26, 0.08)',
        borderWidth: 2,
        fill: true,
        pointRadius: 0,
        pointHoverRadius: 0,
        tension: 0.4,
      },
    ],
  }
}

const getChartOptions = () => ({
  responsive: true,
  maintainAspectRatio: true,
  plugins: {
    legend: { display: false },
  },
  scales: {
    y: {
      display: false,
      beginAtZero: true,
    },
    x: {
      display: false,
    },
  },
})
</script>

<template>
  <div class="card rounded-3xl px-8 pt-8 pb-8 flex flex-col">
    <div class="flex-1">
      <p class="text-sm font-medium text-gray-500 dark:text-gray-400">{{ title }}</p>
      <p class="text-4xl font-bold mt-2 font-display text-gray-900 dark:text-white">{{ value }}</p>
    </div>
    
    <div class="h-16 w-full mt-6 -ml-2 -mr-2">
      <Line 
        :data="getChartConfig(trendData)" 
        :options="getChartOptions()"
      />
    </div>
  </div>
</template>
