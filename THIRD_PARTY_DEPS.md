# 第三方依赖说明

本文档列出项目中访问第三方网站或服务的地方。

## 第三方服务依赖

### 1. ECharts CDN（必需）

**位置**: `templates/map.html`

**依赖项**:
- **CSS**: `https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.css`
- **JavaScript**: `https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js`

**用途**: 
- 提供地图可视化功能
- 用于渲染中国地图和城市标记

**影响**: 
- ⚠️ **必需依赖**：如果无法访问此CDN，地图功能将无法使用
- 依赖 jsDelivr CDN 服务可用性
- 需要网络连接

**解决方案**:
1. **下载到本地**（推荐）：
   ```bash
   # 下载ECharts文件
   mkdir -p static/lib/echarts
   curl -o static/lib/echarts/echarts.min.js https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js
   curl -o static/lib/echarts/echarts.min.css https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.css
   
   # 修改 templates/map.html
   # 将 CDN 链接改为本地路径
   ```

2. **使用其他CDN**：
   - 可以使用 unpkg、cdnjs 等替代CDN

### 2. 阿里云DataV地图数据（可选）

**位置**: `static/js/map.js` 第32行

**依赖项**:
- **API**: `https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json`

**用途**: 
- 加载中国地图的GeoJSON数据
- 用于显示地图边界

**影响**: 
- ⚠️ **可选依赖**：如果无法访问，会回退到散点图模式
- 代码中已有错误处理，不会导致应用崩溃
- 需要网络连接

**当前处理方式**:
```javascript
try {
    const response = await fetch('https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json');
    geoJson = await response.json();
    echarts.registerMap('china', geoJson);
} catch (error) {
    console.warn('无法加载地图数据，使用散点图模式:', error);
    // 回退到散点图模式
}
```

**解决方案**:
1. **下载地图数据到本地**（推荐）：
   ```bash
   # 下载地图数据
   mkdir -p static/data
   curl -o static/data/china.json https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json
   
   # 修改 static/js/map.js
   # 将 fetch URL 改为本地路径
   ```

2. **使用其他地图数据源**：
   - 可以使用其他提供中国地图GeoJSON的服务
   - 或使用ECharts官方提供的地图数据

## 依赖总结

| 服务 | 类型 | 必需性 | 用途 | 影响 |
|------|------|--------|------|------|
| jsDelivr CDN | CDN | ⚠️ 必需 | ECharts库 | 地图无法显示 |
| 阿里云DataV | API | ✅ 可选 | 地图边界数据 | 回退到散点图模式 |

## 离线部署建议

如果需要在离线环境或内网环境部署，建议：

### 方案一：下载所有依赖到本地

1. **下载ECharts**:
   ```bash
   mkdir -p static/lib/echarts
   cd static/lib/echarts
   wget https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js
   wget https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.css
   ```

2. **下载地图数据**:
   ```bash
   mkdir -p static/data
   cd static/data
   wget https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json -O china.json
   ```

3. **修改代码引用本地文件**:
   - `templates/map.html`: 将CDN链接改为 `{{ url_for('static', filename='lib/echarts/echarts.min.js') }}`
   - `static/js/map.js`: 将fetch URL改为本地路径

### 方案二：使用Docker构建时下载

在 `Dockerfile` 中添加下载步骤：

```dockerfile
# 下载ECharts
RUN mkdir -p /app/static/lib/echarts && \
    curl -o /app/static/lib/echarts/echarts.min.js https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js && \
    curl -o /app/static/lib/echarts/echarts.min.css https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.css

# 下载地图数据
RUN mkdir -p /app/static/data && \
    curl -o /app/static/data/china.json https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json
```

## 网络要求

### 必需网络访问
- ✅ **ECharts CDN**: 应用启动时需要访问（或使用本地文件）

### 可选网络访问
- ⚠️ **地图数据API**: 首次加载地图时访问（失败不影响基本功能）

## 安全检查

### CDN安全
- jsDelivr 是可信的CDN服务
- 使用固定版本号（5.4.3）确保稳定性
- 建议在生产环境使用本地文件

### API安全
- 阿里云DataV是阿里云官方服务
- 仅读取公开的地图数据，不涉及敏感信息
- 建议下载到本地使用

## 性能影响

1. **首次加载**: 需要从CDN下载ECharts（约500KB）
2. **地图加载**: 需要下载地图数据（约2-5MB）
3. **后续访问**: 浏览器缓存可减少重复下载

## 建议

1. **开发环境**: 可以使用CDN，方便快速开发
2. **生产环境**: 建议下载到本地，提高可靠性和性能
3. **离线环境**: 必须下载所有依赖到本地

