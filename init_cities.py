"""
初始化城市数据脚本
从CSV文件或手动添加城市数据到数据库
"""
from app import app, db, City
import csv
import os

# 中国主要地级市数据（示例，实际应该从完整数据源导入）
CITIES_DATA = [
    # 直辖市
    {'name': '北京', 'province': '北京', 'coordinates': '116.4074,39.9042'},
    {'name': '上海', 'province': '上海', 'coordinates': '121.4737,31.2304'},
    {'name': '天津', 'province': '天津', 'coordinates': '117.2008,39.0842'},
    {'name': '重庆', 'province': '重庆', 'coordinates': '106.5516,29.5630'},
    
    # 广东
    {'name': '广州', 'province': '广东', 'coordinates': '113.2644,23.1291'},
    {'name': '深圳', 'province': '广东', 'coordinates': '114.0579,22.5431'},
    {'name': '珠海', 'province': '广东', 'coordinates': '113.5767,22.2707'},
    {'name': '佛山', 'province': '广东', 'coordinates': '113.1214,23.0215'},
    {'name': '东莞', 'province': '广东', 'coordinates': '113.7518,23.0207'},
    {'name': '中山', 'province': '广东', 'coordinates': '113.3928,22.5170'},
    {'name': '惠州', 'province': '广东', 'coordinates': '114.4158,23.1123'},
    {'name': '汕头', 'province': '广东', 'coordinates': '116.6819,23.3541'},
    {'name': '湛江', 'province': '广东', 'coordinates': '110.3647,21.2707'},
    {'name': '江门', 'province': '广东', 'coordinates': '113.0819,22.5787'},
    
    # 浙江
    {'name': '杭州', 'province': '浙江', 'coordinates': '120.1551,30.2741'},
    {'name': '宁波', 'province': '浙江', 'coordinates': '121.5440,29.8683'},
    {'name': '温州', 'province': '浙江', 'coordinates': '120.6994,28.0006'},
    {'name': '嘉兴', 'province': '浙江', 'coordinates': '120.7509,30.7627'},
    {'name': '湖州', 'province': '浙江', 'coordinates': '120.0868,30.8944'},
    {'name': '绍兴', 'province': '浙江', 'coordinates': '120.5820,29.9974'},
    {'name': '金华', 'province': '浙江', 'coordinates': '119.6474,29.0791'},
    {'name': '台州', 'province': '浙江', 'coordinates': '121.4208,28.6561'},
    
    # 江苏
    {'name': '南京', 'province': '江苏', 'coordinates': '118.7969,32.0603'},
    {'name': '苏州', 'province': '江苏', 'coordinates': '120.5853,31.2989'},
    {'name': '无锡', 'province': '江苏', 'coordinates': '120.3013,31.5747'},
    {'name': '常州', 'province': '江苏', 'coordinates': '119.9744,31.8107'},
    {'name': '徐州', 'province': '江苏', 'coordinates': '117.2838,34.2058'},
    {'name': '南通', 'province': '江苏', 'coordinates': '120.8564,32.0162'},
    {'name': '扬州', 'province': '江苏', 'coordinates': '119.4127,32.3942'},
    {'name': '镇江', 'province': '江苏', 'coordinates': '119.4528,32.2044'},
    
    # 四川
    {'name': '成都', 'province': '四川', 'coordinates': '104.0668,30.5728'},
    {'name': '绵阳', 'province': '四川', 'coordinates': '104.6790,31.4675'},
    {'name': '德阳', 'province': '四川', 'coordinates': '104.3979,31.1269'},
    {'name': '南充', 'province': '四川', 'coordinates': '106.1107,30.8378'},
    {'name': '宜宾', 'province': '四川', 'coordinates': '104.6432,28.7518'},
    {'name': '乐山', 'province': '四川', 'coordinates': '103.7657,29.5820'},
    
    # 山东
    {'name': '济南', 'province': '山东', 'coordinates': '117.0009,36.6758'},
    {'name': '青岛', 'province': '山东', 'coordinates': '120.3826,36.0671'},
    {'name': '烟台', 'province': '山东', 'coordinates': '121.3914,37.5393'},
    {'name': '潍坊', 'province': '山东', 'coordinates': '119.1071,36.7093'},
    {'name': '临沂', 'province': '山东', 'coordinates': '118.3264,35.0653'},
    {'name': '淄博', 'province': '山东', 'coordinates': '118.0549,36.8139'},
    
    # 湖北
    {'name': '武汉', 'province': '湖北', 'coordinates': '114.3162,30.5810'},
    {'name': '宜昌', 'province': '湖北', 'coordinates': '111.2865,30.6919'},
    {'name': '襄阳', 'province': '湖北', 'coordinates': '112.1224,32.0090'},
    {'name': '荆州', 'province': '湖北', 'coordinates': '112.2397,30.3352'},
    
    # 湖南
    {'name': '长沙', 'province': '湖南', 'coordinates': '112.9388,28.2282'},
    {'name': '株洲', 'province': '湖南', 'coordinates': '113.1337,27.8274'},
    {'name': '湘潭', 'province': '湖南', 'coordinates': '112.9440,27.8297'},
    {'name': '衡阳', 'province': '湖南', 'coordinates': '112.5719,26.8932'},
    
    # 河南
    {'name': '郑州', 'province': '河南', 'coordinates': '113.6254,34.7466'},
    {'name': '洛阳', 'province': '河南', 'coordinates': '112.4540,34.6197'},
    {'name': '开封', 'province': '河南', 'coordinates': '114.3074,34.7971'},
    {'name': '新乡', 'province': '河南', 'coordinates': '113.9268,35.3030'},
    
    # 陕西
    {'name': '西安', 'province': '陕西', 'coordinates': '108.9398,34.3416'},
    {'name': '宝鸡', 'province': '陕西', 'coordinates': '107.2379,34.3619'},
    {'name': '咸阳', 'province': '陕西', 'coordinates': '108.7093,34.3334'},
    {'name': '延安', 'province': '陕西', 'coordinates': '109.4897,36.5965'},
    
    # 福建
    {'name': '福州', 'province': '福建', 'coordinates': '119.2965,26.0745'},
    {'name': '厦门', 'province': '福建', 'coordinates': '118.1108,24.4798'},
    {'name': '泉州', 'province': '福建', 'coordinates': '118.5859,24.9089'},
    {'name': '漳州', 'province': '福建', 'coordinates': '117.6762,24.5170'},
    
    # 安徽
    {'name': '合肥', 'province': '安徽', 'coordinates': '117.2272,31.8206'},
    {'name': '芜湖', 'province': '安徽', 'coordinates': '118.3765,31.3263'},
    {'name': '蚌埠', 'province': '安徽', 'coordinates': '117.3632,32.9397'},
    {'name': '安庆', 'province': '安徽', 'coordinates': '117.0536,30.5255'},
    
    # 辽宁
    {'name': '沈阳', 'province': '辽宁', 'coordinates': '123.4315,41.8057'},
    {'name': '大连', 'province': '辽宁', 'coordinates': '121.6147,38.9140'},
    {'name': '鞍山', 'province': '辽宁', 'coordinates': '122.9946,41.1085'},
    {'name': '抚顺', 'province': '辽宁', 'coordinates': '123.9572,41.8809'},
    
    # 吉林
    {'name': '长春', 'province': '吉林', 'coordinates': '125.3235,43.8171'},
    {'name': '吉林', 'province': '吉林', 'coordinates': '126.5496,43.8379'},
    {'name': '四平', 'province': '吉林', 'coordinates': '124.3504,43.1664'},
    
    # 黑龙江
    {'name': '哈尔滨', 'province': '黑龙江', 'coordinates': '126.5358,45.8021'},
    {'name': '齐齐哈尔', 'province': '黑龙江', 'coordinates': '123.9182,47.3543'},
    {'name': '大庆', 'province': '黑龙江', 'coordinates': '125.1031,46.5876'},
    
    # 云南
    {'name': '昆明', 'province': '云南', 'coordinates': '102.7146,25.0492'},
    {'name': '大理', 'province': '云南', 'coordinates': '100.2676,25.6065'},
    {'name': '丽江', 'province': '云南', 'coordinates': '100.2277,26.8550'},
    {'name': '西双版纳', 'province': '云南', 'coordinates': '100.7979,22.0094'},
    
    # 贵州
    {'name': '贵阳', 'province': '贵州', 'coordinates': '106.6302,26.6477'},
    {'name': '遵义', 'province': '贵州', 'coordinates': '106.9278,27.7256'},
    {'name': '六盘水', 'province': '贵州', 'coordinates': '104.8304,26.5927'},
    
    # 广西
    {'name': '南宁', 'province': '广西', 'coordinates': '108.3669,22.8170'},
    {'name': '桂林', 'province': '广西', 'coordinates': '110.2992,25.2742'},
    {'name': '柳州', 'province': '广西', 'coordinates': '109.4281,24.3264'},
    {'name': '北海', 'province': '广西', 'coordinates': '109.1199,21.4733'},
    
    # 海南
    {'name': '海口', 'province': '海南', 'coordinates': '110.3308,20.0221'},
    {'name': '三亚', 'province': '海南', 'coordinates': '109.5119,18.2528'},
    
    # 新疆
    {'name': '乌鲁木齐', 'province': '新疆', 'coordinates': '87.6168,43.8256'},
    {'name': '喀什', 'province': '新疆', 'coordinates': '75.9893,39.4704'},
    
    # 西藏
    {'name': '拉萨', 'province': '西藏', 'coordinates': '91.1409,29.6455'},
    
    # 内蒙古
    {'name': '呼和浩特', 'province': '内蒙古', 'coordinates': '111.7519,40.8414'},
    {'name': '包头', 'province': '内蒙古', 'coordinates': '109.8404,40.6574'},
    
    # 宁夏
    {'name': '银川', 'province': '宁夏', 'coordinates': '106.2309,38.4872'},
    
    # 青海
    {'name': '西宁', 'province': '青海', 'coordinates': '101.7782,36.6171'},
    
    # 甘肃
    {'name': '兰州', 'province': '甘肃', 'coordinates': '103.8343,36.0611'},
    {'name': '敦煌', 'province': '甘肃', 'coordinates': '94.6643,40.1411'},
    
    # 江西
    {'name': '南昌', 'province': '江西', 'coordinates': '115.8921,28.6765'},
    {'name': '九江', 'province': '江西', 'coordinates': '115.9928,29.7051'},
    {'name': '景德镇', 'province': '江西', 'coordinates': '117.2147,29.2926'},
    
    # 河北
    {'name': '石家庄', 'province': '河北', 'coordinates': '114.5149,38.0428'},
    {'name': '唐山', 'province': '河北', 'coordinates': '118.1802,39.6305'},
    {'name': '秦皇岛', 'province': '河北', 'coordinates': '119.6005,39.9354'},
    
    # 山西
    {'name': '太原', 'province': '山西', 'coordinates': '112.5489,37.8706'},
    {'name': '大同', 'province': '山西', 'coordinates': '113.2980,40.0759'},
]

def init_cities():
    """初始化城市数据"""
    with app.app_context():
        # 先创建所有表
        db.create_all()
        print("数据库表创建完成")
        
        # 检查是否已有数据
        if City.query.count() > 0:
            print("城市数据已存在，跳过初始化")
            return
        
        print(f"开始导入 {len(CITIES_DATA)} 个城市...")
        
        for city_data in CITIES_DATA:
            city = City(**city_data)
            db.session.add(city)
        
        db.session.commit()
        print("城市数据导入完成！")

if __name__ == '__main__':
    init_cities()

