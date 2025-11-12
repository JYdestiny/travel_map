// 地图应用主逻辑
let mapChart;
let currentViewMode = 'my'; // 'my' 或 'group'
let currentGroupId = null;
let myCities = [];
let groupCities = [];
let mapInitialized = false; // 地图初始化标志

// 等待ECharts加载完成
function waitForECharts() {
    return new Promise((resolve) => {
        if (typeof echarts !== 'undefined') {
            resolve();
            return;
        }
        
        // 监听ECharts加载事件
        window.addEventListener('echartsLoaded', function() {
            // 再等待一小段时间确保echarts对象可用
            setTimeout(resolve, 100);
        }, { once: true });
        
        // 如果事件已经触发，轮询检查
        let checkCount = 0;
        const checkInterval = setInterval(() => {
            if (typeof echarts !== 'undefined') {
                clearInterval(checkInterval);
                resolve();
            } else if (checkCount++ > 50) {
                // 50次检查后（约5秒）超时
                clearInterval(checkInterval);
                console.error('ECharts加载超时');
                resolve(); // 仍然resolve，让应用继续运行
            }
        }, 100);
    });
}

// 初始化
document.addEventListener('DOMContentLoaded', async function() {
    // 等待ECharts加载完成
    await waitForECharts();
    
    // 检查ECharts是否可用
    if (typeof echarts === 'undefined') {
        console.error('ECharts未加载，地图无法显示');
        document.getElementById('china-map').innerHTML = '<div style="padding: 20px; text-align: center; color: #666;">地图库加载失败，请刷新页面重试</div>';
        return;
    }
    
    await initMap();
    mapInitialized = true;
    loadMyCities();
    loadGroups();
    setupEventListeners();
});

// 初始化地图
async function initMap() {
    const mapDom = document.getElementById('china-map');
    
    // 检查DOM元素是否存在
    if (!mapDom) {
        console.error('地图容器元素不存在');
        return;
    }
    
    // 检查ECharts是否可用
    if (typeof echarts === 'undefined') {
        console.error('ECharts未定义，无法初始化地图');
        mapDom.innerHTML = '<div style="padding: 20px; text-align: center; color: #666;">地图库未加载</div>';
        return;
    }
    
    try {
        mapChart = echarts.init(mapDom);
        if (!mapChart) {
            throw new Error('ECharts初始化失败');
        }
    } catch (error) {
        console.error('地图初始化错误:', error);
        mapDom.innerHTML = '<div style="padding: 20px; text-align: center; color: #666;">地图初始化失败: ' + error.message + '</div>';
        return;
    }
    
    // 尝试加载中国地图数据（城市级别）
    try {
        // 方案1: 尝试加载包含城市级别的完整地图
        // 优先使用本地文件，失败时使用在线API
        let geoJson = null;
        let mapName = 'china';
        
        // 尝试从本地文件加载
        try {
            const localMapUrl = '/static/data/china.json';
            const localResponse = await fetch(localMapUrl);
            if (localResponse.ok) {
                geoJson = await localResponse.json();
                console.log('成功从本地加载地图数据');
            } else {
                throw new Error('本地文件不存在');
            }
        } catch (localError) {
            console.warn('本地地图文件加载失败，尝试从在线API加载:', localError);
            // 如果本地文件加载失败，尝试从在线API加载
            try {
                const response = await fetch('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json');
                if (response.ok) {
                    geoJson = await response.json();
                    console.log('成功从在线API加载地图数据');
                } else {
                    throw new Error('在线API加载失败');
                }
            } catch (apiError) {
                console.warn('在线API加载也失败，使用散点图模式:', apiError);
            }
        }
        
        if (geoJson) {
            try {
                echarts.registerMap(mapName, geoJson);
                console.log('地图数据注册成功');
            } catch (registerError) {
                console.warn('地图数据注册失败:', registerError);
                geoJson = null; // 标记为失败，使用散点图模式
            }
        }
        
        // 如果有地图数据，使用geo配置
        if (geoJson) {
            const option = {
                geo: {
                    map: mapName,
                    roam: true,
                    zoom: 1.2,
                    itemStyle: {
                        areaColor: '#E8F4FF',
                        borderColor: '#4A90E2',
                        borderWidth: 1.5
                    },
                    emphasis: {
                        itemStyle: {
                            areaColor: '#B8D9FF',
                            borderColor: '#2E7BD6',
                            borderWidth: 2
                        }
                    },
                    label: {
                        show: true,
                        fontSize: 12,
                        color: '#333',
                        fontWeight: 'normal'
                    },
                    labelLayout: function(params) {
                        // 只显示省份名称，不显示城市名称（避免过于拥挤）
                        if (params.rect.width < 50 || params.rect.height < 30) {
                            return { hide: true };
                        }
                        return null;
                    }
                },
                tooltip: {
                    trigger: 'item',
                    formatter: function(params) {
                        if (params.seriesType === 'scatter' && params.data) {
                            // 散点图（城市）的提示
                            return params.data.name + '<br/>' + (params.data.info || '');
                        }
                        // 地图区域的提示
                        return params.name;
                    }
                },
                series: []
            };
            
            mapChart.setOption(option);
            console.log('地图初始化成功（使用geo模式，城市级别标记）');
        } else {
            // 如果没有地图数据，使用散点图模式
            throw new Error('无地图数据，使用散点图模式');
        }
    } catch (error) {
        console.warn('无法加载地图数据，使用散点图模式:', error);
        // 如果无法加载地图，使用散点图模式
        try {
            const option = {
                tooltip: {
                    trigger: 'item',
                    formatter: function(params) {
                        if (params.data) {
                            return params.data.name + '<br/>' + (params.data.info || '');
                        }
                        return params.name;
                    }
                },
                xAxis: {
                    type: 'value',
                    show: false,
                    min: 70,
                    max: 140
                },
                yAxis: {
                    type: 'value',
                    show: false,
                    min: 15,
                    max: 55
                },
                series: []
            };
            
            mapChart.setOption(option);
            console.log('地图初始化成功（使用散点图模式）');
        } catch (fallbackError) {
            console.error('散点图模式初始化也失败:', fallbackError);
            const mapDom = document.getElementById('china-map');
            if (mapDom) {
                mapDom.innerHTML = '<div style="padding: 20px; text-align: center; color: #666;">地图初始化失败，请刷新页面重试</div>';
            }
        }
    }
    
    // 确保地图容器有尺寸
    if (mapDom.offsetWidth === 0 || mapDom.offsetHeight === 0) {
        console.warn('地图容器尺寸为0，等待容器渲染');
        setTimeout(() => {
            if (mapChart) {
                mapChart.resize();
            }
        }, 100);
    }
    
    // 监听地图点击事件
    if (mapChart) {
        mapChart.on('click', function(params) {
            if (params.componentType === 'series' && params.data) {
                showCityDetails(params.data);
            }
        });
    }
    
    // 监听窗口大小变化
    window.addEventListener('resize', function() {
        if (mapChart) {
            mapChart.resize();
        }
    });
    
    // 延迟调整大小，确保DOM完全渲染
    setTimeout(() => {
        if (mapChart) {
            mapChart.resize();
        }
    }, 200);
}

// 加载我的城市数据
async function loadMyCities() {
    try {
        const response = await fetch('/api/my-cities');
        myCities = await response.json();
        console.log('加载城市数据:', myCities.length, '个城市');
        updateMapMarkers();
        updateTravelRecords();
    } catch (error) {
        console.error('加载城市数据失败:', error);
    }
}

// 加载用户组数据
async function loadGroups() {
    try {
        const response = await fetch('/api/groups');
        const groups = await response.json();
        const groupSelect = document.getElementById('group-select');
        groupSelect.innerHTML = '<option value="">选择用户组</option>';
        
        groups.forEach(group => {
            const option = document.createElement('option');
            option.value = group.id;
            option.textContent = group.name;
            groupSelect.appendChild(option);
        });
        
        updateGroupsList(groups);
    } catch (error) {
        console.error('加载用户组失败:', error);
    }
}

// 更新地图标记
function updateMapMarkers() {
    // 确保地图已初始化
    if (!mapInitialized || !mapChart) {
        console.warn('地图尚未初始化，延迟更新标记');
        setTimeout(updateMapMarkers, 200);
        return;
    }
    
    const cities = currentViewMode === 'my' ? myCities : groupCities;
    
    // 如果没有城市数据，只清除标记
    if (cities.length === 0) {
        const mapContainer = document.getElementById('china-map');
        const existingMarkers = mapContainer.querySelectorAll('.city-marker');
        existingMarkers.forEach(marker => marker.remove());
        
        // 清除散点图
        mapChart.setOption({
            series: [{
                type: 'scatter',
                data: []
            }]
        }, true);
        return;
    }
    
    // 清除现有标记
    const mapContainer = document.getElementById('china-map');
    const existingMarkers = mapContainer.querySelectorAll('.city-marker');
    existingMarkers.forEach(marker => marker.remove());
    
    // 准备散点数据
    const scatterData = cities.map(city => {
        if (city.coordinates) {
            const [lng, lat] = city.coordinates.split(',').map(Number);
            return {
                name: city.name,
                value: [lng, lat],
                info: city.travel_date || '',
                cityData: city
            };
        }
        return null;
    }).filter(Boolean);
    
    if (scatterData.length === 0) {
        return;
    }
    
    // 获取当前地图配置
    let currentOption = mapChart.getOption();
    const hasGeo = currentOption.geo && currentOption.geo.length > 0 && currentOption.geo[0];
    
    const seriesOption = {
        type: 'scatter',
        data: scatterData,
        symbolSize: function(value, params) {
            // 根据数据动态调整标记大小
            return 14;
        },
        itemStyle: {
            color: '#FF6B6B',
            shadowBlur: 10,
            shadowColor: 'rgba(255, 107, 107, 0.5)'
        },
        emphasis: {
            itemStyle: {
                color: '#FF4757',
                shadowBlur: 15
            },
            scale: true,
            scaleSize: 1.5
        },
        label: {
            show: true,
            position: 'right',
            formatter: function(params) {
                return params.data.name;
            },
            fontSize: 11,
            color: '#333',
            fontWeight: 'normal',
            offset: [8, 0], // 增加偏移，确保不遮挡头像
            backgroundColor: 'rgba(255, 255, 255, 0.8)',
            padding: [2, 4],
            borderRadius: 3
        },
        labelLayout: {
            hideOverlap: true,
            moveOverlap: 'shiftY'
        }
    };
    
    if (hasGeo) {
        seriesOption.coordinateSystem = 'geo';
    } else {
        // 如果没有geo，使用x/y轴
        seriesOption.xAxisIndex = 0;
        seriesOption.yAxisIndex = 0;
    }
    
    // 更新地图配置，保留原有配置
    const updateOption = {
        series: [seriesOption]
    };
    
    mapChart.setOption(updateOption, false); // 不合并，直接替换series
    
    // 延迟添加头像标记，等待地图渲染完成
    setTimeout(() => {
        cities.forEach(city => {
            if (city.coordinates) {
                const [lng, lat] = city.coordinates.split(',').map(Number);
                addCityMarker(city, lng, lat);
            }
        });
    }, 600); // 增加延迟时间确保地图完全渲染
}

// 添加城市标记（头像）
function addCityMarker(city, lng, lat) {
    const mapContainer = document.getElementById('china-map');
    
    // 使用ECharts的转换方法获取像素坐标
    let pixel;
    try {
        const hasGeo = mapChart.getOption().geo && mapChart.getOption().geo[0];
        if (hasGeo) {
            pixel = mapChart.convertToPixel('geo', [lng, lat]);
        } else {
            // 如果没有geo，需要将地理坐标转换为像素坐标
            // 使用简化的墨卡托投影
            const mapRect = mapContainer.getBoundingClientRect();
            const x = ((lng - 70) / (140 - 70)) * mapRect.width;
            const y = ((55 - lat) / (55 - 15)) * mapRect.height;
            pixel = [x, y];
        }
    } catch (e) {
        console.warn('坐标转换失败:', e, city.name);
        return;
    }
    
    if (!pixel || pixel.length < 2 || isNaN(pixel[0]) || isNaN(pixel[1])) {
        console.warn('无效的像素坐标:', pixel, city.name);
        return;
    }
    
    // 确保坐标在可视区域内
    const mapRect = mapContainer.getBoundingClientRect();
    if (pixel[0] < 0 || pixel[0] > mapRect.width || pixel[1] < 0 || pixel[1] > mapRect.height) {
        // 坐标可能在可视区域外，但仍然添加标记（用户可以通过缩放查看）
    }
    
    const marker = document.createElement('div');
    marker.className = 'city-marker';
    marker.style.position = 'absolute';
    // 将头像稍微向左上偏移，避免遮挡右侧的城市名称标签
    marker.style.left = (pixel[0] - 15) + 'px';
    marker.style.top = (pixel[1] - 11) + 'px';
    marker.style.pointerEvents = 'auto';
    marker.style.zIndex = '50'; // 降低z-index，确保标签在上层
    marker.title = city.name + (city.travel_date ? ' - ' + city.travel_date : '');
    
    if (currentViewMode === 'my') {
        // 我的地图：显示自己的头像
        if (city.avatar) {
            const avatar = document.createElement('img');
            avatar.className = 'city-avatar';
            avatar.src = city.avatar;
            avatar.alt = city.name;
            avatar.onerror = function() {
                this.style.display = 'none';
                const initials = document.createElement('div');
                initials.className = 'city-avatar-initials';
                initials.textContent = city.avatar_initials || '我';
                marker.appendChild(initials);
            };
            marker.appendChild(avatar);
        } else {
            const initials = document.createElement('div');
            initials.className = 'city-avatar-initials';
            initials.textContent = city.avatar_initials || '我';
            marker.appendChild(initials);
        }
    } else {
        // 组地图：显示多个访问者的头像
        if (city.visitors && city.visitors.length > 0) {
            city.visitors.slice(0, 3).forEach((visitor, index) => {
                const avatarContainer = document.createElement('div');
                avatarContainer.style.position = 'relative';
                avatarContainer.style.display = 'inline-block';
                // 头像变小了，重叠间距也相应减小
                avatarContainer.style.marginLeft = index > 0 ? '-6px' : '0';
                avatarContainer.style.zIndex = 10 - index;
                
                const avatar = document.createElement('img');
                avatar.className = 'city-avatar';
                avatar.src = visitor.avatar || '';
                avatar.alt = visitor.username;
                avatar.onerror = function() {
                    this.style.display = 'none';
                    const initials = document.createElement('div');
                    initials.className = 'city-avatar-initials';
                    initials.textContent = visitor.avatar_initials;
                    avatarContainer.appendChild(initials);
                };
                avatarContainer.appendChild(avatar);
                marker.appendChild(avatarContainer);
            });
            if (city.visitors.length > 3) {
                const more = document.createElement('div');
                more.className = 'city-avatar-initials';
                more.textContent = '+' + (city.visitors.length - 3);
                more.style.fontSize = '8px';
                more.style.width = '22px';
                more.style.height = '22px';
                marker.appendChild(more);
            }
        }
    }
    
    mapContainer.appendChild(marker);
    
    // 监听地图缩放和移动，更新标记位置
    mapChart.on('georoam', function() {
        updateMarkerPositions();
    });
}

// 更新旅行记录列表
function updateTravelRecords() {
    const recordsContainer = document.getElementById('travel-records');
    recordsContainer.innerHTML = '';
    
    if (myCities.length === 0) {
        recordsContainer.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">还没有旅行记录</p>';
        return;
    }
    
    myCities.forEach(city => {
        const recordItem = document.createElement('div');
        recordItem.className = 'record-item';
        recordItem.innerHTML = `
            <h4>${city.name}</h4>
            ${city.travel_date ? `<p>📅 ${city.travel_date}</p>` : ''}
            ${city.message ? `<p>${city.message}</p>` : ''}
            ${city.travel_image ? `<img src="${city.travel_image}" alt="${city.name}">` : ''}
            <div class="record-actions">
                <button class="btn-delete" onclick="deleteTravel(${city.record_id})">删除</button>
            </div>
        `;
        recordsContainer.appendChild(recordItem);
    });
}

// 更新用户组列表
function updateGroupsList(groups) {
    const groupsList = document.getElementById('groups-list');
    groupsList.innerHTML = '';
    
    if (groups.length === 0) {
        groupsList.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">还没有加入任何组</p>';
        return;
    }
    
    groups.forEach(group => {
        const groupItem = document.createElement('div');
        groupItem.className = 'group-item';
        groupItem.textContent = group.name;
        groupItem.onclick = () => switchToGroupView(group.id);
        groupsList.appendChild(groupItem);
    });
}

// 切换到组视图
async function switchToGroupView(groupId) {
    currentViewMode = 'group';
    currentGroupId = groupId;
    
    document.getElementById('view-mode-btn').textContent = '我的地图';
    document.getElementById('group-select').style.display = 'block';
    document.getElementById('group-select').value = groupId;
    
    try {
        const response = await fetch(`/api/group-cities?group_id=${groupId}`);
        if (response.ok) {
            groupCities = await response.json();
            updateMapMarkers();
        }
    } catch (error) {
        console.error('加载组数据失败:', error);
    }
}

// 切换到我的地图视图
function switchToMyView() {
    currentViewMode = 'my';
    currentGroupId = null;
    
    document.getElementById('view-mode-btn').textContent = '我的地图';
    document.getElementById('group-select').style.display = 'none';
    
    updateMapMarkers();
}

// 设置事件监听
function setupEventListeners() {
    // 添加旅行记录表单
    document.getElementById('travel-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = new FormData();
        formData.append('city_name', document.getElementById('city-name').value);
        formData.append('travel_date', document.getElementById('travel-date').value);
        formData.append('companion', document.getElementById('companion').value);
        formData.append('message', document.getElementById('message').value);
        
        const imageFile = document.getElementById('travel-image').files[0];
        if (imageFile) {
            formData.append('image', imageFile);
        }
        
        try {
            const response = await fetch('/api/add-travel', {
                method: 'POST',
                body: formData
            });
            
            if (response.ok) {
                const result = await response.json();
                if (result.success) {
                    alert('添加成功！');
                    document.getElementById('travel-form').reset();
                    // 重新加载城市数据并更新地图
                    await loadMyCities();
                    // 确保地图更新
                    setTimeout(() => {
                        updateMapMarkers();
                    }, 300);
                }
            } else {
                const error = await response.json();
                alert(error.error || '添加失败');
            }
        } catch (error) {
            console.error('添加旅行记录失败:', error);
            alert('添加失败，请重试');
        }
    });
    
    // 视图切换按钮
    document.getElementById('view-mode-btn').addEventListener('click', function() {
        if (currentViewMode === 'my') {
            // 切换到组视图（需要先选择组）
            const groupSelect = document.getElementById('group-select');
            if (groupSelect.value) {
                switchToGroupView(parseInt(groupSelect.value));
            } else {
                alert('请先选择一个用户组');
            }
        } else {
            switchToMyView();
        }
    });
    
    // 组选择
    document.getElementById('group-select').addEventListener('change', function() {
        if (this.value) {
            switchToGroupView(parseInt(this.value));
        } else {
            switchToMyView();
        }
    });
    
    // 创建组按钮
    document.getElementById('create-group-btn').addEventListener('click', function() {
        document.getElementById('create-group-modal').style.display = 'block';
    });
    
    // 加入组按钮
    document.getElementById('join-group-btn').addEventListener('click', function() {
        const groupId = prompt('请输入要加入的组ID:');
        if (groupId) {
            const parsedId = parseInt(groupId);
            if (isNaN(parsedId) || parsedId <= 0) {
                alert('请输入有效的组ID（必须是正整数）');
                return;
            }
            joinGroup(parsedId);
        }
    });
    
    // 创建组表单
    document.getElementById('create-group-form').addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = {
            name: document.getElementById('group-name').value,
            description: document.getElementById('group-description').value
        };
        
        try {
            const response = await fetch('/api/create-group', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });
            
            if (response.ok) {
                const result = await response.json();
                alert('创建成功！');
                document.getElementById('create-group-modal').style.display = 'none';
                document.getElementById('create-group-form').reset();
                loadGroups();
            }
        } catch (error) {
            console.error('创建组失败:', error);
            alert('创建失败，请重试');
        }
    });
    
    // 头像上传
    document.getElementById('avatar-input').addEventListener('change', async function() {
        const file = this.files[0];
        if (file) {
            const formData = new FormData();
            formData.append('avatar', file);
            
            try {
                const response = await fetch('/api/upload-avatar', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const result = await response.json();
                    alert('上传成功！');
                    location.reload();
                } else {
                    alert('上传失败');
                }
            } catch (error) {
                console.error('上传头像失败:', error);
                alert('上传失败，请重试');
            }
        }
    });
    
    // 模态框关闭
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', function() {
            this.closest('.modal').style.display = 'none';
        });
    });
    
    window.addEventListener('click', function(e) {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });
    
    // 窗口大小改变时重新计算标记位置
    window.addEventListener('resize', function() {
        if (mapChart) {
            mapChart.resize();
            setTimeout(updateMarkerPositions, 100);
        }
    });
}

// 更新所有标记的位置
function updateMarkerPositions() {
    const mapContainer = document.getElementById('china-map');
    const markers = mapContainer.querySelectorAll('.city-marker');
    const cities = currentViewMode === 'my' ? myCities : groupCities;
    
    cities.forEach((city, index) => {
        if (city.coordinates && markers[index]) {
            const [lng, lat] = city.coordinates.split(',').map(Number);
            let pixel;
            try {
                const hasGeo = mapChart.getOption().geo && mapChart.getOption().geo[0];
                if (hasGeo) {
                    pixel = mapChart.convertToPixel('geo', [lng, lat]);
                } else {
                    pixel = [lng, lat];
                }
            } catch (e) {
                return;
            }
            
            if (pixel && pixel.length >= 2) {
                markers[index].style.left = pixel[0] + 'px';
                markers[index].style.top = pixel[1] + 'px';
            }
        }
    });
}

// 删除旅行记录
async function deleteTravel(recordId) {
    if (!confirm('确定要删除这条记录吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/delete-travel/${recordId}`, {
            method: 'POST'
        });
        
        if (response.ok) {
            alert('删除成功！');
            loadMyCities();
        }
    } catch (error) {
        console.error('删除失败:', error);
        alert('删除失败，请重试');
    }
}

// 加入组
async function joinGroup(groupId) {
    // 验证 groupId
    if (!groupId || isNaN(groupId) || groupId <= 0) {
        alert('无效的组ID');
        return;
    }
    
    try {
        const response = await fetch('/api/join-group', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ group_id: groupId })
        });
        
        if (response.ok) {
            const result = await response.json();
            if (result.success) {
                alert('加入成功！');
                loadGroups();
            }
        } else {
            const error = await response.json();
            alert(error.error || '加入失败');
        }
    } catch (error) {
        console.error('加入组失败:', error);
        alert('加入失败，请重试');
    }
}

// 显示城市详情
function showCityDetails(data) {
    const modal = document.getElementById('city-modal');
    const cityName = document.getElementById('modal-city-name');
    const modalContent = document.getElementById('modal-content');
    
    cityName.textContent = data.name;
    modalContent.innerHTML = `
        <p>旅行日期: ${data.info || '未设置'}</p>
    `;
    
    modal.style.display = 'block';
}

