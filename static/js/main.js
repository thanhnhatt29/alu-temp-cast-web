// Initialize Chart
const chartDom = document.getElementById('main-chart');
const myChart = echarts.init(chartDom);

const option = {
    title: {
        text: 'Casting Process Parameters'
    },
    tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' },
        formatter: function (params) {
            if (!params || params.length === 0) return '';

            // Get index from the first param (all series share same x-axis index)
            const index = params[0].dataIndex;
            const date = params[0].axisValue;

            // Access metadata using global/accessible arrays
            const heatInfo = (window.heatIds && window.heatIds[index]) ? window.heatIds[index] : 'N/A';
            const prodInfo = (window.prodCounters && window.prodCounters[index]) ? window.prodCounters[index] : 'N/A';

            let html = `<b>${date}</b><br/>`;
            html += `Heat ID: ${heatInfo}<br/>`;
            html += `Prod Counter: ${prodInfo}<br/><br/>`;

            params.forEach(param => {
                const color = param.color; // Get series color
                html += `<span style="display:inline-block;margin-right:5px;border-radius:10px;width:9px;height:9px;background-color:${color};"></span>`;
                html += `${param.seriesName}: ${param.value}<br/>`;
            });

            return html;
        }
    },
    legend: {
        data: ['Speed', 'Temperature']
    },
    grid: {
        left: '3%',
        right: '4%',
        bottom: '10%', // Make room for slider
        containLabel: true
    },
    toolbox: {
        feature: {
            dataZoom: { yAxisIndex: 'none' },
            restore: {},
            saveAsImage: {}
        }
    },
    // Enable Data Zoom
    dataZoom: [
        {
            type: 'inside',
            start: 0,
            end: 100
        },
        {
            type: 'slider'
        }
    ],
    xAxis: {
        type: 'category',
        boundaryGap: false,
        data: [] // To be populated
    },
    yAxis: [
        {
            type: 'value',
            name: 'Speed (m/min)',
            position: 'left',
            axisLine: { show: true, lineStyle: { color: '#5470C6' } },
            axisLabel: { formatter: '{value}' }
        },
        {
            type: 'value',
            name: 'Temperature (°C)',
            position: 'right',
            axisLine: { show: true, lineStyle: { color: '#91CC75' } },
            axisLabel: { formatter: '{value} °C' }
        }
    ],
    series: [
        {
            name: 'Speed',
            type: 'line',
            yAxisIndex: 0,
            data: [],
            itemStyle: { color: '#5470C6' },
            showSymbol: false,  // Performance optimization for large data
            large: true
        },
        {
            name: 'Temperature',
            type: 'line',
            yAxisIndex: 1,
            data: [],
            itemStyle: { color: '#91CC75' },
            showSymbol: false,
            large: true
        }
    ]
};

myChart.setOption(option);

// Function to fetch and update chart
async function updateChart() {
    myChart.showLoading();
    scatterChart.showLoading();

    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;

    if (!startDate || !endDate) {
        alert("Please select both Start Date and End Date.");
        myChart.hideLoading();
        return;
    }

    try {
        let url = '/api/data';
        const params = new URLSearchParams();
        if (startDate) params.append('start_date', startDate);
        if (endDate) params.append('end_date', endDate);

        if (params.toString()) url += '?' + params.toString();

        const response = await fetch(url);
        const data = await response.json();

        // Store metadata globally for tooltip access
        window.heatIds = data.heat_id;
        window.prodCounters = data.prod_counter;

        myChart.setOption({
            xAxis: {
                data: data.dates
            },
            series: [
                {
                    name: 'Speed',
                    data: data.speed
                },
                {
                    name: 'Temperature',
                    data: data.temperature
                }
            ]
        });

        // Update Scatter Chart
        // Update Scatter Chart
        if (data.scatter_data && data.scatter_data.length > 0) {
            scatterChart.setOption({
                series: [{
                    data: data.scatter_data
                }]
            });
        } else {
            scatterChart.setOption({ series: [{ data: [] }] });
        }

    } catch (error) {
        console.error('Error fetching data:', error);
        alert('Failed to load data');
    } finally {
        myChart.hideLoading();
        scatterChart.hideLoading();
    }
}

// Initialize Scatter Chart
const scatterDom = document.getElementById('scatter-chart');
const scatterChart = echarts.init(scatterDom);

const scatterOption = {
    title: {
        text: 'Correlation: Temperature vs Speed (SAE1006AL Variants)',
        left: 'center'
    },
    xAxis: {
        name: 'Temperature (°C)',
        type: 'value',
        scale: true
    },
    yAxis: {
        name: 'Speed (m/min)',
        type: 'value',
        scale: true
    },
    tooltip: {
        trigger: 'item',
        formatter: function (params) {
            return `Temp: ${params.value[0]} °C<br/>Speed: ${params.value[1]} m/min`;
        }
    },
    series: [
        {
            type: 'scatter',
            symbolSize: 5,
            itemStyle: {
                color: '#FF5733'
            },
            data: []
        }
    ]
};

scatterChart.setOption(scatterOption);

// Handle window resize for both charts
window.addEventListener('resize', function () {
    myChart.resize();
    scatterChart.resize();
});
