<template>
  <div class="chart-card">
    <div class="chart-card-header" v-if="title">
      <span class="title">{{ title }}</span>
      <slot name="extra"></slot>
    </div>
    <div class="chart-card-body">
      <div class="chart-wrapper" ref="chartRef"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  title: String,
  option: {
    type: Object,
    required: true
  }
})

const chartRef = ref(null)
let chart = null

function initChart() {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value)
    chart.setOption(props.option)
  }
}

function handleResize() {
  chart?.resize()
}

watch(() => props.option, (newOption) => {
  if (chart) {
    chart.setOption(newOption, true)
  }
}, { deep: true })

onMounted(() => {
  initChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
})
</script>

<style lang="scss" scoped>
.chart-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  
  .chart-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #f0f2f5;
    
    .title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .chart-card-body {
    padding: 20px;
    
    .chart-wrapper {
      width: 100%;
      height: 300px;
    }
  }
}
</style>
