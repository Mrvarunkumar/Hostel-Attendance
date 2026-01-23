from flask import Flask, jsonify, render_template, request, send_file, redirect, url_for, session
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import cv2
import numpy as np
import face_recognition
import pickle
import base64
from io import BytesIO
from PIL import Image
import json

app = Flask(__name__)
CORS(app)

# Setup database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['FACE_DATA_FOLDER'] = 'face_data'
app.config['ENCODINGS_FILE'] = 'face_encodings.pkl'

db = SQLAlchemy(app)

# Create face data folder if not exists
if not os.path.exists(app.config['FACE_DATA_FOLDER']):
    os.makedirs(app.config['FACE_DATA_FOLDER'])

# ========== DATABASE MODELS ==========
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usn = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), default='')
    email = db.Column(db.String(120), default='')
    hostel = db.Column(db.String(50), default='')
    room = db.Column(db.String(10), default='')
    face_encodings = db.Column(db.Text, default='')  # Store face encodings as JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    usn = db.Column(db.String(20))
    name = db.Column(db.String(100))
    date = db.Column(db.String(10))
    time = db.Column(db.String(8))
    confidence = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ========== FACE RECOGNITION FUNCTIONS ==========

def base64_to_image(base64_string):
    """Convert base64 string to numpy image array"""
    try:
        # Remove data URL prefix if present
        if 'base64,' in base64_string:
            base64_string = base64_string.split('base64,')[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)
        image = Image.open(BytesIO(image_data))
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    except Exception as e:
        print(f"Error converting base64 to image: {e}")
        return None

def image_to_base64(image_array):
    """Convert numpy image array to base64 string"""
    try:
        # Convert BGR to RGB
        if len(image_array.shape) == 3 and image_array.shape[2] == 3:
            image_rgb = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image_array
            
        # Convert to PIL Image
        image = Image.fromarray(image_rgb)
        
        # Convert to base64
        buffered = BytesIO()
        image.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    except Exception as e:
        print(f"Error converting image to base64: {e}")
        return None

def encode_face(image_array):
    """Extract face encodings from image"""
    try:
        # Convert BGR to RGB (face_recognition uses RGB)
        rgb_image = cv2.cvtColor(image_array, cv2.COLOR_BGR2RGB)
        
        # Find face locations
        face_locations = face_recognition.face_locations(rgb_image, model='hog')
        
        if len(face_locations) == 0:
            return []
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
        
        return face_encodings
    except Exception as e:
        print(f"Error encoding face: {e}")
        return []

def compare_faces(known_encoding, face_encoding_to_check, tolerance=0.6):
    """Compare face encodings and return True if match"""
    try:
        results = face_recognition.compare_faces(
            [known_encoding], 
            face_encoding_to_check, 
            tolerance=tolerance
        )
        return results[0] if results else False
    except:
        return False

def find_face_match(face_encoding, tolerance=0.6):
    """Find matching student for face encoding"""
    try:
        students = Student.query.filter(Student.face_encodings != '').all()
        
        for student in students:
            if student.face_encodings:
                try:
                    # Load stored encodings
                    stored_encodings = json.loads(student.face_encodings)
                    
                    for stored_encoding in stored_encodings:
                        # Convert list back to numpy array
                        stored_array = np.array(stored_encoding)
                        
                        # Compare faces
                        match = compare_faces(stored_array, face_encoding, tolerance)
                        
                        if match:
                            # Calculate face distance for confidence
                            face_distance = face_recognition.face_distance([stored_array], face_encoding)[0]
                            confidence = max(0, min(100, (1 - face_distance) * 100))
                            return student, confidence
                except:
                    continue
        
        return None, 0.0
    except Exception as e:
        print(f"Error finding face match: {e}")
        return None, 0.0

# ========== HTML ROUTES ==========

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin_login_page():
    return render_template('admin.html')

@app.route('/admin.html')
def admin_html():
    return render_template('admin.html')

@app.route('/add_student')
def add_student_page():
    return render_template('add_student.html')

@app.route('/add_student.html')
def add_student_html():
    return render_template('add_student.html')

@app.route('/attendance')
def attendance_page():
    return render_template('attendance.html')

@app.route('/attendance.html')
def attendance_html():
    return render_template('attendance.html')

@app.route('/admin_dashboard')
def admin_dashboard_page():
    return render_template('admin_dashboard.html')

@app.route('/admin_dashboard.html')
def admin_dashboard_html():
    return render_template('admin_dashboard.html')

@app.route('/index.html')
def index_html():
    return render_template('index.html')

# ========== FORM PROCESSING ROUTES ==========

@app.route('/admin_dashboard', methods=['POST'])
def admin_login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if username == 'VTU_admin' and password == 'VTUklbg@123':
        session['admin_logged_in'] = True
        session['admin_username'] = username
        return redirect('/admin_dashboard')
    else:
        return render_template('admin.html')

# ========== FACE RECOGNITION API ROUTES ==========

@app.route('/api/register_with_face', methods=['POST'])
def register_with_face():
    """Register student with face capture"""
    try:
        data = request.json
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Extract data
        name = data.get('name', '').strip()
        usn = data.get('usn', '').strip().upper()
        face_image_base64 = data.get('face_image', '')
        
        if not name or not usn:
            return jsonify({'success': False, 'error': 'Name and USN are required'}), 400
        
        if not face_image_base64:
            return jsonify({'success': False, 'error': 'Face image is required'}), 400
        
        # Check if USN exists
        existing = Student.query.filter_by(usn=usn).first()
        if existing:
            return jsonify({'success': False, 'error': 'USN already exists'}), 400
        
        # Convert base64 to image
        image_array = base64_to_image(face_image_base64)
        if image_array is None:
            return jsonify({'success': False, 'error': 'Invalid image format'}), 400
        
        # Extract face encodings
        face_encodings = encode_face(image_array)
        
        if len(face_encodings) == 0:
            return jsonify({'success': False, 'error': 'No face detected in image'}), 400
        
        # Convert encodings to list for storage
        encodings_list = [encoding.tolist() for encoding in face_encodings]
        
        # Create new student
        student = Student(
            usn=usn,
            name=name,
            phone=data.get('phone', '').strip(),
            email=data.get('email', '').strip(),
            hostel=data.get('hostel', '').strip(),
            room=data.get('room', '').strip(),
            face_encodings=json.dumps(encodings_list)
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Student registered successfully with face data',
            'student': {
                'usn': student.usn,
                'name': student.name,
                'face_encodings_count': len(encodings_list)
            }
        })
        
    except Exception as e:
        print(f"Registration error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/verify_face', methods=['POST'])
def verify_face():
    """Verify face and return student information"""
    try:
        data = request.json
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        face_image_base64 = data.get('face_image', '')
        
        if not face_image_base64:
            return jsonify({'success': False, 'error': 'Face image is required'}), 400
        
        # Convert base64 to image
        image_array = base64_to_image(face_image_base64)
        if image_array is None:
            return jsonify({'success': False, 'error': 'Invalid image format'}), 400
        
        # Extract face encodings
        face_encodings = encode_face(image_array)
        
        if len(face_encodings) == 0:
            return jsonify({'success': False, 'error': 'No face detected'}), 400
        
        # Find matching student
        student, confidence = find_face_match(face_encodings[0])
        
        if student and confidence > 60:  # 60% confidence threshold
            return jsonify({
                'success': True,
                'verified': True,
                'student': {
                    'usn': student.usn,
                    'name': student.name,
                    'hostel': student.hostel,
                    'room': student.room
                },
                'confidence': round(confidence, 2)
            })
        else:
            return jsonify({
                'success': True,
                'verified': False,
                'confidence': round(confidence, 2) if student else 0.0
            })
            
    except Exception as e:
        print(f"Face verification error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/submit_attendance', methods=['POST'])
def submit_attendance():
    """Submit attendance with face verification"""
    try:
        data = request.json
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        face_image_base64 = data.get('face_image', '')
        student_usn = data.get('student_USN', '').strip().upper()
        
        # Method 1: Face verification only (no USN required)
        if face_image_base64 and not student_usn:
            # Convert base64 to image
            image_array = base64_to_image(face_image_base64)
            if image_array is None:
                return jsonify({'success': False, 'error': 'Invalid image format'}), 400
            
            # Extract face encodings
            face_encodings = encode_face(image_array)
            
            if len(face_encodings) == 0:
                return jsonify({'success': False, 'error': 'No face detected'}), 400
            
            # Find matching student
            student, confidence = find_face_match(face_encodings[0])
            
            if not student or confidence < 60:
                return jsonify({
                    'success': False, 
                    'error': f'Face not recognized. Confidence: {round(confidence, 2)}%'
                }), 400
            
            student_usn = student.usn
        
        # Method 2: USN with face verification
        elif student_usn and face_image_base64:
            # Find student
            student = Student.query.filter_by(usn=student_usn).first()
            if not student:
                return jsonify({'success': False, 'error': 'Student not found'}), 404
            
            # Convert base64 to image
            image_array = base64_to_image(face_image_base64)
            if image_array is None:
                return jsonify({'success': False, 'error': 'Invalid image format'}), 400
            
            # Extract face encodings
            face_encodings = encode_face(image_array)
            
            if len(face_encodings) == 0:
                return jsonify({'success': False, 'error': 'No face detected'}), 400
            
            # Verify face matches student
            if student.face_encodings:
                stored_encodings = json.loads(student.face_encodings)
                matched = False
                confidence = 0.0
                
                for stored_encoding in stored_encodings:
                    stored_array = np.array(stored_encoding)
                    match = compare_faces(stored_array, face_encodings[0])
                    
                    if match:
                        matched = True
                        face_distance = face_recognition.face_distance([stored_array], face_encodings[0])[0]
                        confidence = (1 - face_distance) * 100
                        break
                
                if not matched:
                    return jsonify({
                        'success': False, 
                        'error': f'Face does not match student. Confidence: {round(confidence, 2)}%'
                    }), 400
            
            student_obj = student
        
        else:
            return jsonify({'success': False, 'error': 'Provide either face image or USN with face image'}), 400
        
        # Check if attendance already marked today
        today = datetime.now().strftime('%Y-%m-%d')
        existing = Attendance.query.filter_by(usn=student_obj.usn, date=today).first()
        
        if existing:
            return jsonify({
                'success': False, 
                'error': 'Attendance already marked today',
                'attendance': {
                    'time': existing.time,
                    'date': existing.date
                }
            }), 400
        
        # Create attendance record
        attendance = Attendance(
            student_id=student_obj.id,
            usn=student_obj.usn,
            name=student_obj.name,
            date=today,
            time=datetime.now().strftime('%H:%M:%S'),
            confidence=confidence
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Attendance marked successfully',
            'attendance': {
                'usn': student_obj.usn,
                'name': student_obj.name,
                'date': today,
                'time': attendance.time,
                'confidence': round(confidence, 2) if 'confidence' in locals() else 'N/A'
            }
        })
        
    except Exception as e:
        print(f"Attendance submission error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/enroll_face', methods=['POST'])
def enroll_face():
    """Enroll face for existing student"""
    try:
        data = request.json
        
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        usn = data.get('usn', '').strip().upper()
        face_image_base64 = data.get('face_image', '')
        
        if not usn or not face_image_base64:
            return jsonify({'success': False, 'error': 'USN and face image are required'}), 400
        
        # Find student
        student = Student.query.filter_by(usn=usn).first()
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        # Convert base64 to image
        image_array = base64_to_image(face_image_base64)
        if image_array is None:
            return jsonify({'success': False, 'error': 'Invalid image format'}), 400
        
        # Extract face encodings
        face_encodings = encode_face(image_array)
        
        if len(face_encodings) == 0:
            return jsonify({'success': False, 'error': 'No face detected in image'}), 400
        
        # Convert encodings to list for storage
        encodings_list = [encoding.tolist() for encoding in face_encodings]
        
        # Update student with face encodings
        student.face_encodings = json.dumps(encodings_list)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Face data enrolled successfully',
            'student': {
                'usn': student.usn,
                'name': student.name,
                'face_encodings_count': len(encodings_list)
            }
        })
        
    except Exception as e:
        print(f"Face enrollment error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== ADMIN API ROUTES ==========

@app.route('/api/students/with_faces', methods=['GET'])
def get_students_with_faces():
    """Get statistics about students with face data"""
    try:
        total_students = Student.query.count()
        students_with_faces = Student.query.filter(Student.face_encodings != '').count()
        
        return jsonify({
            'success': True,
            'count': total_students,
            'students_with_faces': students_with_faces,
            'percentage': round((students_with_faces / total_students * 100) if total_students > 0 else 0, 2)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/students/face_status', methods=['GET'])
def get_students_face_status():
    """Get list of students with their face enrollment status"""
    try:
        students = Student.query.all()
        
        student_list = []
        for student in students:
            has_face = bool(student.face_encodings and student.face_encodings.strip())
            
            if has_face:
                try:
                    encodings = json.loads(student.face_encodings)
                    face_count = len(encodings)
                except:
                    face_count = 0
                    has_face = False
            else:
                face_count = 0
            
            student_list.append({
                'usn': student.usn,
                'name': student.name,
                'has_face': has_face,
                'face_count': face_count,
                'hostel': student.hostel or '-',
                'room': student.room or '-'
            })
        
        return jsonify({
            'success': True,
            'count': len(student_list),
            'students': student_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/students/<usn>/face_data', methods=['DELETE'])
def delete_face_data(usn):
    """Delete face data for a student"""
    try:
        student = Student.query.filter_by(usn=usn.upper()).first()
        if not student:
            return jsonify({'success': False, 'error': 'Student not found'}), 404
        
        student.face_encodings = ''
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Face data deleted successfully'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== OTHER API ROUTES ==========

@app.route('/api/students', methods=['GET'])
def get_students():
    try:
        students = Student.query.order_by(Student.usn).all()
        
        student_list = []
        for student in students:
            student_list.append({
                'id': student.id,
                'usn': student.usn,
                'name': student.name,
                'phone': student.phone or '-',
                'email': student.email or '-',
                'hostel': student.hostel or '-',
                'room': student.room or '-',
                'has_face': bool(student.face_encodings and student.face_encodings.strip()),
                'created_at': student.created_at.strftime('%Y-%m-%d') if student.created_at else '-'
            })
        
        return jsonify({
            'success': True,
            'count': len(student_list),
            'students': student_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/attendance', methods=['GET'])
def get_attendance():
    try:
        today = datetime.now().strftime('%Y-%m-%d')
        records = Attendance.query.filter_by(date=today).order_by(Attendance.created_at.desc()).all()
        
        attendance_list = []
        for record in records:
            attendance_list.append({
                'id': record.id,
                'usn': record.usn,
                'name': record.name,
                'date': record.date,
                'time': record.time,
                'confidence': f"{record.confidence:.2f}%" if record.confidence else 'N/A',
                'status': 'Present'
            })
        
        return jsonify({
            'success': True,
            'count': len(attendance_list),
            'attendance': attendance_list
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'students_count': Student.query.count(),
        'students_with_faces': Student.query.filter(Student.face_encodings != '').count(),
        'attendance_today': Attendance.query.filter_by(
            date=datetime.now().strftime('%Y-%m-%d')).count(),
        'face_recognition': 'enabled'
    })

@app.route('/api/admin/login', methods=['POST'])
def api_admin_login():
    try:
        data = request.json
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({'success': False, 'error': 'Username and password required'}), 400
        
        username = data['username']
        password = data['password']
        
        if username == 'VTU_admin' and password == 'VTUklbg@123':
            session['admin_logged_in'] = True
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'admin': {
                    'username': username,
                    'name': 'System Administrator'
                }
            })
        else:
            return jsonify({'success': False, 'error': 'Invalid credentials'}), 401
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== STATIC FILE ROUTES ==========

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_file(f'static/{filename}')

# ========== INITIALIZE DATABASE ==========
def initialize_database():
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create default admin if not exists
        if not Admin.query.filter_by(username='VTU_admin').first():
            admin = Admin(username='VTU_admin', password='VTUklbg@123')
            db.session.add(admin)
            db.session.commit()
            print("✅ Created default admin: VTU_admin / VTUklbg@123")
        
        # Add sample students if database is empty
        if Student.query.count() == 0:
            sample_students = [
                Student(usn='1MS23CS001', name='John Doe', hostel='A Block', room='101'),
                Student(usn='1MS23CS002', name='Jane Smith', hostel='B Block', room='102'),
                Student(usn='1MS23CS003', name='Robert Johnson', hostel='C Block', room='103'),
                Student(usn='1MS23CS004', name='Emily Davis', hostel='D Block', room='104'),
                Student(usn='1MS23CS005', name='Michael Wilson', hostel='E Block', room='105'),
            ]
            db.session.add_all(sample_students)
            db.session.commit()
            print(f"✅ Created {len(sample_students)} sample students")
        
        print("✅ Database initialized successfully")

# ========== MAIN ENTRY POINT ==========
if __name__ == '__main__':
    # Check for required dependencies
    try:
        import face_recognition
        print("✅ face_recognition library available")
    except ImportError:
        print("❌ ERROR: face_recognition library not installed")
        print("   Install it with: pip install face-recognition")
        exit(1)
    
    try:
        import dlib
        print("✅ dlib library available")
    except ImportError:
        print("❌ ERROR: dlib library not installed")
        print("   Install it with: pip install dlib")
        exit(1)
    
    # Initialize database
    initialize_database()
    
    # Display startup information
    print("\n" + "="*60)
    print("🚀 VTU HOSTEL ATTENDANCE SYSTEM WITH FACE RECOGNITION")
    print("="*60)
    print("🌐 Home Page: http://localhost:5000")
    print("📊 API Status: http://localhost:5000/api/health")
    print("🔑 Admin Login: VTU_admin / VTUklbg@123")
    
    # Display sample students
    with app.app_context():
        students = Student.query.limit(5).all()
        if students:
            print("\n📋 Available Sample Students:")
            for student in students:
                print(f"   • {student.usn} - {student.name}")
    
    print("\n📞 Available Pages:")
    print("   http://localhost:5000/              - Home")
    print("   http://localhost:5000/admin         - Admin Login")
    print("   http://localhost:5000/add_student   - Add Student (with face)")
    print("   http://localhost:5000/attendance    - Mark Attendance (face verification)")
    print("   http://localhost:5000/admin_dashboard - Admin Dashboard")
    
    print("\n🔧 Face Recognition APIs:")
    print("   POST /api/register_with_face  - Register student with face")
    print("   POST /api/verify_face         - Verify face")
    print("   POST /api/submit_attendance   - Submit attendance with face")
    print("   POST /api/enroll_face         - Enroll face for existing student")
    print("   GET  /api/students/face_status - Check face enrollment status")
    
    print("="*60)
    print("\n✅ Server starting on http://localhost:5000")
    print("   Press Ctrl+C to stop the server\n")
    
    # Start the Flask server
    app.run(debug=True, host='0.0.0.0', port=5000)