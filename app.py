import datetime
import math
import io
from flask import Flask, render_template, request, jsonify, send_file, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
from config import Config

# ReportLab Imports
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

app = Flask(__name__)
app.config.from_object(Config)

# --- SECURITY GUARD: Forces login for all pages except login/register ---
@app.before_request
def require_login():
    allowed_routes = ['login', 'register', 'static']
    if request.endpoint not in allowed_routes and 'user_id' not in session:
        return redirect(url_for('login'))

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB'],
            port=app.config['MYSQL_PORT']
        )
        return connection
    except Error as e:
        print(f"Database Connection Error: {e}")
        return None

# --- CORE ALGORITHMIC ENGINES ---

def calculate_flames(name1, name2):
    n1 = list(name1.lower().replace(" ", ""))
    n2 = list(name2.lower().replace(" ", ""))
    
    for char in n1[:]:
        if char in n2:
            n1.remove(char)
            n2.remove(char)
            
    count = len(n1) + len(n2)
    flames = ["Friends", "Love", "Affection", "Marriage", "Enemies", "Siblings"]
    
    if count == 0:
        return "Friends"
        
    idx = 0
    while len(flames) > 1:
        idx = (idx + count - 1) % len(flames)
        flames.pop(idx)
        
    return flames[0]

def get_zodiac(date_obj):
    day = date_obj.day
    month = date_obj.month
    
    if (month == 3 and day >= 21) or (month == 4 and day <= 19): return "Aries"
    elif (month == 4 and day >= 20) or (month == 5 and day <= 20): return "Taurus"
    elif (month == 5 and day >= 21) or (month == 6 and day <= 20): return "Gemini"
    elif (month == 6 and day >= 21) or (month == 7 and day <= 22): return "Cancer"
    elif (month == 7 and day >= 23) or (month == 8 and day <= 22): return "Leo"
    elif (month == 8 and day >= 23) or (month == 9 and day <= 22): return "Virgo"
    elif (month == 9 and day >= 23) or (month == 10 and day <= 22): return "Libra"
    elif (month == 10 and day >= 23) or (month == 11 and day <= 21): return "Scorpio"
    elif (month == 11 and day >= 22) or (month == 12 and day <= 21): return "Sagittarius"
    elif (month == 12 and day >= 22) or (month == 1 and day <= 19): return "Capricorn"
    elif (month == 1 and day >= 20) or (month == 2 and day <= 18): return "Aquarius"
    else: return "Pisces"

def get_zodiac_compatibility(z1, z2):
    elements = {
        "Aries": "Fire", "Leo": "Fire", "Sagittarius": "Fire",
        "Taurus": "Earth", "Virgo": "Earth", "Capricorn": "Earth",
        "Gemini": "Air", "Libra": "Air", "Aquarius": "Air",
        "Cancer": "Water", "Scorpio": "Water", "Pisces": "Water"
    }
    el1, el2 = elements[z1], elements[z2]
    if el1 == el2: return "High", 95
    elif (el1 in ["Fire", "Air"] and el2 in ["Fire", "Air"]) or (el1 in ["Earth", "Water"] and el2 in ["Earth", "Water"]):
        return "Medium", 75
    return "Low", 45

def get_life_path_number(date_obj):
    digits = f"{date_obj.year}{date_obj.month:02d}{date_obj.day:02d}"
    total = sum(int(d) for d in digits)
    while total > 9:
        total = sum(int(d) for d in str(total))
    return total

def calculate_compatibility(n1, n2, dob1, dob2, flames_res, zodiac_score, lp1, lp2):
    set1, set2 = set(n1.lower().replace(" ", "")), set(n2.lower().replace(" ", ""))
    common_chars = len(set1.intersection(set2))
    name_score = min(40, (common_chars * 10) + 15)
    
    flames_map = {"Love": 30, "Marriage": 30, "Affection": 25, "Friends": 20, "Siblings": 15, "Enemies": 5}
    fl_score = flames_map.get(flames_res, 15)
    
    num_score = 30 if lp1 == lp2 or abs(lp1 - lp2) in [2, 4, 6] else 15
    
    total_score = name_score + fl_score + zodiac_score + num_score
    max_possible = 195
    
    score = math.ceil((total_score / max_possible) * 100)
    return min(100, max(30, score))

def generate_summary(flames, score):
    if score >= 85: return "An extraordinary cosmic bond! Your energies align nearly flawlessly, hinting at deep spiritual connection."
    elif score >= 70: return "A highly harmonic connection with strong pillars of mutual understanding, affection, and structural stability."
    elif score >= 50: return "A healthy mix of commonalities and unique perspectives. Growth relies on clear, authentic communication."
    return "A dynamic connection that presents learning curbs. Spark and structural evolution will demand intentional effort."

# --- APPLICATION ROUTES ---
# --- AUTHENTICATION ROUTES ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()
            cursor.close()
            db.close()
            
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['user_name'] = user['full_name']
                return redirect(url_for('home'))
            else:
                return render_template('login.html', error="Invalid cosmic credentials. Try again.")
                
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    password = request.form.get('password')
    
    hashed_password = generate_password_hash(password)
    
    db = get_db_connection()
    if db:
        try:
            cursor = db.cursor()
            cursor.execute("INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)", 
                           (full_name, email, hashed_password))
            db.commit()
            cursor.close()
            db.close()
            return redirect(url_for('login'))
        except Error as e:
            print(f"Database error during registration: {e}")
            return render_template('login.html', error="Email already exists in the matrix.")
            
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json or request.form
    name1 = data.get('name1', '').strip()
    name2 = data.get('name2', '').strip()
    dob1_str = data.get('dob1', '')
    dob2_str = data.get('dob2', '')

    if not all([name1, name2, dob1_str, dob2_str]):
        return jsonify({'error': 'All fields are strictly required'}), 400

    try:
        dob1 = datetime.datetime.strptime(dob1_str, '%Y-%m-%d').date()
        dob2 = datetime.datetime.strptime(dob2_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format formatting'}), 400

    flames_res = calculate_flames(name1, name2)
    z1, z2 = get_zodiac(dob1), get_zodiac(dob2)
    z_label, z_score = get_zodiac_compatibility(z1, z2)
    lp1, lp2 = get_life_path_number(dob1), get_life_path_number(dob2)
    
    comp_score = calculate_compatibility(name1, name2, dob1, dob2, flames_res, z_score, lp1, lp2)
    num_match = "Harmonious Connection" if abs(lp1 - lp2) in [0, 2, 4, 6] else "Complementary Paths"
    
    db = get_db_connection()
    inserted_id = None
    if db:
        try:
            cursor = db.cursor()
            query = """INSERT INTO relationship_history 
                       (name1, dob1, name2, dob2, result, compatibility, zodiac_match, numerology_match) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name1, dob1, name2, dob2, flames_res, comp_score, f"{z1} + {z2} ({z_label})", f"LPN {lp1} & {lp2} - {num_match}"))
            db.commit()
            inserted_id = cursor.lastrowid
            cursor.close()
            db.close()
        except Error as e:
            print(f"Failed writing payload records to database: {e}")

    return jsonify({
        'id': inserted_id,
        'name1': name1, 'name2': name2,
        'dob1': dob1_str, 'dob2': dob2_str,
        'flames': flames_res,
        'compatibility': comp_score,
        'zodiac1': z1, 'zodiac2': z2, 'zodiac_match': z_label,
        'lp1': lp1, 'lp2': lp2, 'numerology_match': num_match,
        'summary': generate_summary(flames_res, comp_score)
    })

@app.route('/history')
def history():
    db = get_db_connection()
    records = []
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM relationship_history ORDER BY created_at DESC")
        records = cursor.fetchall()
        cursor.close()
        db.close()
    return render_template('history.html', records=records)

@app.route('/admin')
def admin():
    db = get_db_connection()
    metrics = {'total': 0, 'avg_comp': 0, 'top_flames': 'None'}
    chart_data = {'labels': [], 'counts': [], 'scores': []}
    
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) as count, AVG(compatibility) as avg_c FROM relationship_history")
        res = cursor.fetchone()
        if res and res['count'] > 0:
            metrics['total'] = res['count']
            metrics['avg_comp'] = round(res['avg_c'], 1)
            
        cursor.execute("SELECT result, COUNT(*) as count FROM relationship_history GROUP BY result ORDER BY count DESC LIMIT 1")
        fl_res = cursor.fetchone()
        if fl_res: metrics['top_flames'] = fl_res['result']
        
        cursor.execute("SELECT result, COUNT(*) as cnt FROM relationship_history GROUP BY result")
        for r in cursor.fetchall():
            chart_data['labels'].append(r['result'])
            chart_data['counts'].append(r['cnt'])
            
        cursor.execute("SELECT compatibility FROM relationship_history ORDER BY created_at DESC LIMIT 20")
        chart_data['scores'] = [r['compatibility'] for r in cursor.fetchall()]
        
        cursor.close()
        db.close()
        
    return render_template('admin.html', metrics=metrics, chart_data=chart_data)

@app.route('/download/<int:record_id>')
def download_pdf(record_id):
    db = get_db_connection()
    if not db:
        return "Database Connection Refused", 500
        
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM relationship_history WHERE id = %s", (record_id,))
    record = cursor.fetchone()
    cursor.close()
    db.close()
    
    if not record:
        return "Record Profile Identification Matrix Broken", 404

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=26, textColor=colors.HexColor("#FF2A7A"), alignment=1, spaceAfter=20)
    text_style = ParagraphStyle('TextStyle', parent=styles['Normal'], fontSize=12, leading=16, textColor=colors.HexColor("#2C3E50"))
    h2_style = ParagraphStyle('H2Style', parent=styles['Heading2'], fontSize=16, textColor=colors.HexColor("#6C5CE7"), spaceBefore=12, spaceAfter=6)

    story.append(Paragraph("HeartSync Compatibility Blueprint Report", title_style))
    story.append(Spacer(1, 15))
    
    data = [
        [Paragraph("<b>Metric Parameters</b>", text_style), Paragraph("<b>Analysis Output</b>", text_style)],
        [Paragraph("Primary Profile Pair", text_style), Paragraph(f"{record['name1']} & {record['name2']}", text_style)],
        [Paragraph("FLAMES Trajectory Result", text_style), Paragraph(record['result'], text_style)],
        [Paragraph("Blended Compatibility Ratio", text_style), Paragraph(f"{record['compatibility']}%", text_style)],
        [Paragraph("Zodiac Alignment Matrix", text_style), Paragraph(record['zodiac_match'], text_style)],
        [Paragraph("Numerology Life Path Resonance", text_style), Paragraph(record['numerology_match'], text_style)],
        [Paragraph("Calculated Evaluation Date", text_style), Paragraph(str(record['created_at']), text_style)]
    ]
    
    t = Table(data, colWidths=[200, 300])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (1,0), colors.HexColor("#F8F9FA")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0,0), (-1,-1), 10),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    
    story.append(t)
    story.append(Spacer(1, 20))
    story.append(Paragraph("Dynamic Summary Diagnosis", h2_style))
    story.append(Paragraph(generate_summary(record['result'], record['compatibility']), text_style))
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"HeartSync_Report_{record_id}.pdf",
        mimetype="application/pdf"
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)