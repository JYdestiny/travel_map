from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
from PIL import Image

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///travel_map.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'avatars'), exist_ok=True)
os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'travels'), exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# 数据库模型
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar_path = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    travel_records = db.relationship('TravelRecord', backref='user', lazy=True)
    group_memberships = db.relationship('GroupMember', backref='user', lazy=True)

class City(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    province = db.Column(db.String(50))
    coordinates = db.Column(db.String(50))  # 格式: "lng,lat"
    
    travel_records = db.relationship('TravelRecord', backref='city', lazy=True)

class TravelRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    city_id = db.Column(db.Integer, db.ForeignKey('city.id'), nullable=False)
    travel_date = db.Column(db.Date)
    companion = db.Column(db.String(200))
    message = db.Column(db.Text)
    image_path = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class UserGroup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    members = db.relationship('GroupMember', backref='group', lazy=True)

class GroupMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('user_group.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('group_id', 'user_id', name='unique_group_user'),)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 辅助函数
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_avatar(file, user_id):
    if file and allowed_file(file.filename):
        filename = f"avatar_{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{file.filename.rsplit('.', 1)[1].lower()}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'avatars', filename)
        
        # 处理图片
        img = Image.open(file)
        img.thumbnail((200, 200), Image.Resampling.LANCZOS)
        img.save(filepath)
        
        return f"avatars/{filename}"
    return None

def save_travel_image(file, record_id):
    if file and allowed_file(file.filename):
        filename = f"travel_{record_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{file.filename.rsplit('.', 1)[1].lower()}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], 'travels', filename)
        
        # 处理图片
        img = Image.open(file)
        img.thumbnail((800, 800), Image.Resampling.LANCZOS)
        img.save(filepath)
        
        return f"travels/{filename}"
    return None

# 路由
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('map'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return redirect(url_for('map'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('map'))
        else:
            flash('用户名或密码错误')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/map')
@login_required
def map():
    return render_template('map.html')

@app.route('/api/my-cities')
@login_required
def get_my_cities():
    records = TravelRecord.query.filter_by(user_id=current_user.id).all()
    cities_data = []
    for record in records:
        city = City.query.get(record.city_id)
        if city:
            cities_data.append({
                'name': city.name,
                'coordinates': city.coordinates,
                'record_id': record.id,
                'travel_date': record.travel_date.strftime('%Y-%m-%d') if record.travel_date else None,
                'message': record.message,
                'travel_image': url_for('uploaded_file', filename=record.image_path) if record.image_path else None,
                'avatar': url_for('uploaded_file', filename=current_user.avatar_path) if current_user.avatar_path else None,
                'avatar_initials': current_user.username[0].upper() if current_user.username else '?'
            })
    return jsonify(cities_data)

@app.route('/api/group-cities')
@login_required
def get_group_cities():
    group_id = request.args.get('group_id', type=int)
    if not group_id:
        return jsonify([])
    
    # 检查用户是否在组内
    membership = GroupMember.query.filter_by(group_id=group_id, user_id=current_user.id).first()
    if not membership:
        return jsonify({'error': '无权访问该组'}), 403
    
    # 获取组内所有用户的旅行记录
    group_members = GroupMember.query.filter_by(group_id=group_id).all()
    user_ids = [m.user_id for m in group_members]
    
    records = TravelRecord.query.filter(TravelRecord.user_id.in_(user_ids)).all()
    cities_data = {}
    
    for record in records:
        city = City.query.get(record.city_id)
        user = User.query.get(record.user_id)
        if city:
            city_key = city.name
            if city_key not in cities_data:
                cities_data[city_key] = {
                    'name': city.name,
                    'coordinates': city.coordinates,
                    'visitors': []
                }
            
            cities_data[city_key]['visitors'].append({
                'user_id': user.id,
                'username': user.username,
                'avatar': url_for('uploaded_file', filename=user.avatar_path) if user.avatar_path else None,
                'avatar_initials': user.username[0].upper() if user.username else '?',
                'record_id': record.id,
                'travel_date': record.travel_date.strftime('%Y-%m-%d') if record.travel_date else None
            })
    
    return jsonify(list(cities_data.values()))

@app.route('/api/cities')
def get_cities():
    cities = City.query.all()
    return jsonify([{'id': c.id, 'name': c.name, 'province': c.province, 'coordinates': c.coordinates} for c in cities])

@app.route('/api/add-travel', methods=['POST'])
@login_required
def add_travel():
    data = request.form
    city_name = data.get('city_name')
    travel_date = data.get('travel_date')
    companion = data.get('companion')
    message = data.get('message')
    image = request.files.get('image')
    
    # 查找或创建城市
    city = City.query.filter_by(name=city_name).first()
    if not city:
        # 如果城市不存在，需要先添加城市（这里简化处理，实际应该从城市数据库导入）
        flash('城市不存在，请先添加城市')
        return jsonify({'error': '城市不存在'}), 400
    
    # 检查是否已有该城市的记录
    existing = TravelRecord.query.filter_by(user_id=current_user.id, city_id=city.id).first()
    if existing:
        # 更新现有记录
        record = existing
    else:
        record = TravelRecord(user_id=current_user.id, city_id=city.id)
    
    if travel_date:
        record.travel_date = datetime.strptime(travel_date, '%Y-%m-%d').date()
    record.companion = companion
    record.message = message
    
    db.session.add(record)
    db.session.flush()  # 获取record.id
    
    if image:
        image_path = save_travel_image(image, record.id)
        if image_path:
            record.image_path = image_path
    
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/delete-travel/<int:record_id>', methods=['POST'])
@login_required
def delete_travel(record_id):
    record = TravelRecord.query.get_or_404(record_id)
    if record.user_id != current_user.id:
        return jsonify({'error': '无权删除'}), 403
    
    db.session.delete(record)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/groups')
@login_required
def get_groups():
    memberships = GroupMember.query.filter_by(user_id=current_user.id).all()
    groups = []
    for m in memberships:
        group = UserGroup.query.get(m.group_id)
        groups.append({
            'id': group.id,
            'name': group.name,
            'description': group.description
        })
    return jsonify(groups)

@app.route('/api/create-group', methods=['POST'])
@login_required
def create_group():
    data = request.json
    name = data.get('name')
    description = data.get('description', '')
    
    group = UserGroup(name=name, description=description, created_by=current_user.id)
    db.session.add(group)
    db.session.flush()
    
    # 创建者自动加入组
    member = GroupMember(group_id=group.id, user_id=current_user.id)
    db.session.add(member)
    db.session.commit()
    
    return jsonify({'success': True, 'group_id': group.id})

@app.route('/api/join-group', methods=['POST'])
@login_required
def join_group():
    data = request.json
    group_id = data.get('group_id')
    
    # 验证 group_id
    if not group_id:
        return jsonify({'error': '组ID不能为空'}), 400
    
    try:
        group_id = int(group_id)
    except (ValueError, TypeError):
        return jsonify({'error': '无效的组ID'}), 400
    
    # 检查组是否存在
    group = UserGroup.query.get(group_id)
    if not group:
        return jsonify({'error': '组不存在'}), 404
    
    # 检查是否已加入
    existing = GroupMember.query.filter_by(group_id=group_id, user_id=current_user.id).first()
    if existing:
        return jsonify({'error': '已在该组中'}), 400
    
    member = GroupMember(group_id=group_id, user_id=current_user.id)
    db.session.add(member)
    db.session.commit()
    
    return jsonify({'success': True})

@app.route('/api/upload-avatar', methods=['POST'])
@login_required
def upload_avatar():
    if 'avatar' not in request.files:
        return jsonify({'error': '没有文件'}), 400
    
    file = request.files['avatar']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    avatar_path = save_avatar(file, current_user.id)
    if avatar_path:
        current_user.avatar_path = avatar_path
        db.session.commit()
        return jsonify({'success': True, 'avatar_url': url_for('uploaded_file', filename=avatar_path)})
    
    return jsonify({'error': '文件格式不支持'}), 400

@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # 初始化一些示例城市数据（实际应该从完整城市数据库导入）
        if City.query.count() == 0:
            sample_cities = [
                {'name': '北京', 'province': '北京', 'coordinates': '116.4074,39.9042'},
                {'name': '上海', 'province': '上海', 'coordinates': '121.4737,31.2304'},
                {'name': '广州', 'province': '广东', 'coordinates': '113.2644,23.1291'},
                {'name': '深圳', 'province': '广东', 'coordinates': '114.0579,22.5431'},
                {'name': '杭州', 'province': '浙江', 'coordinates': '120.1551,30.2741'},
                {'name': '成都', 'province': '四川', 'coordinates': '104.0668,30.5728'},
                {'name': '西安', 'province': '陕西', 'coordinates': '108.9398,34.3416'},
                {'name': '南京', 'province': '江苏', 'coordinates': '118.7969,32.0603'},
            ]
            for city_data in sample_cities:
                city = City(**city_data)
                db.session.add(city)
            db.session.commit()
    
    # 生产环境使用0.0.0.0以允许外部访问
    import os
    debug_mode = os.getenv('FLASK_ENV') != 'production'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    app.run(host=host, port=port, debug=debug_mode)

