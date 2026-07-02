from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///college.db'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'college123'

db = SQLAlchemy(app)

# Database Models
class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    semester = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    filename = db.Column(db.String(300), nullable=False)

# Routes
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/materials')
def materials():
    category = request.args.get('category', '')
    department = request.args.get('department', '')
    semester = request.args.get('semester', '')

    query = Material.query
    if category:
        query = query.filter_by(category=category)
    if department:
        query = query.filter_by(department=department)
    if semester:
        query = query.filter_by(semester=semester)

    materials = query.all()
    return render_template('materials.html', materials=materials,
                           category=category, department=department,
                           semester=semester)

@app.route('/download/<int:id>')
def download(id):
    material = Material.query.get_or_404(id)
    folder = os.path.join(app.config['UPLOAD_FOLDER'], material.category)
    return send_from_directory(folder, material.filename)
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    success = False
    if request.method == 'POST':
        title = request.form['title']
        department = request.form['department']
        semester = request.form['semester']
        category = request.form['category']
        file = request.files['file']

        if file:
            filename = file.filename
            folder = os.path.join(app.config['UPLOAD_FOLDER'], category)
            file.save(os.path.join(folder, filename))

            material = Material(title=title, department=department,
                                semester=semester, category=category,
                                filename=filename)
            db.session.add(material)
            db.session.commit()
            success = True

    return render_template('upload.html', success=success)

# Create database
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)