import os
import urllib.parse
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import User, Product

main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def sanitize_phone(phone):
    if not phone:
        return ""
    # Keep only digits
    return "".join(c for c in phone if c.isdigit())

# --- Auth Routes ---

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        whatsapp = request.form.get('whatsapp', '').strip()
        
        if not username or not password or not whatsapp:
            flash('Todos los campos son obligatorios.', 'error')
            return redirect(url_for('auth.register'))
            
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('El nombre de usuario ya está registrado.', 'error')
            return redirect(url_for('auth.register'))
            
        new_user = User(username=username, whatsapp_number=whatsapp)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registro exitoso. ¡Inicia sesión ahora!', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f'¡Bienvenido de nuevo, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('main.dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.', 'error')
            
    return render_template('login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente.', 'success')
    return redirect(url_for('main.index'))


# --- Main / Catalog Routes ---

@main_bp.route('/')
def index():
    query = request.args.get('search', '')
    if query:
        products = Product.query.filter(Product.name.ilike(f'%{query}%')).all()
    else:
        products = Product.query.all()
    return render_template('index.html', products=products, search_query=query)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Only show products created by the current user
    products = Product.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', products=products)


@main_bp.route('/product/new', methods=['GET', 'POST'])
@login_required
def new_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price', '0')
        whatsapp_override = request.form.get('whatsapp_override', '').strip()
        
        if not name or not price_str:
            flash('El nombre y el precio son campos obligatorios.', 'error')
            return redirect(url_for('main.new_product'))
            
        try:
            price = float(price_str)
        except ValueError:
            flash('El precio debe ser un número válido.', 'error')
            return redirect(url_for('main.new_product'))
            
        # Handle file upload
        filename = None
        file = request.files.get('image')
        if file and file.filename != '':
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                # Ensure unique filename
                import uuid
                ext = filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
            else:
                flash('Extensión de archivo no permitida. Use PNG, JPG, JPEG, GIF o WEBP.', 'error')
                return redirect(url_for('main.new_product'))
                
        # Create product
        product = Product(
            name=name,
            description=description,
            price=price,
            image_filename=filename,
            whatsapp_number=whatsapp_override if whatsapp_override else None,
            user_id=current_user.id
        )
        db.session.add(product)
        db.session.commit()
        
        flash('Producto agregado exitosamente.', 'success')
        return redirect(url_for('main.dashboard'))
        
    return render_template('product_form.html', title='Agregar Nuevo Producto', product=None)


@main_bp.route('/product/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    
    # Check ownership
    if product.user_id != current_user.id:
        flash('No tienes permiso para editar este producto.', 'error')
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price', '0')
        whatsapp_override = request.form.get('whatsapp_override', '').strip()
        
        if not name or not price_str:
            flash('El nombre y el precio son obligatorios.', 'error')
            return redirect(url_for('main.edit_product', id=id))
            
        try:
            price = float(price_str)
        except ValueError:
            flash('El precio debe ser un número válido.', 'error')
            return redirect(url_for('main.edit_product', id=id))
            
        # Handle file upload
        file = request.files.get('image')
        if file and file.filename != '':
            if allowed_file(file.filename):
                # Delete old file if exists
                if product.image_filename:
                    old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], product.image_filename)
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except Exception:
                            pass
                            
                filename = secure_filename(file.filename)
                import uuid
                ext = filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                product.image_filename = filename
            else:
                flash('Extensión de archivo no permitida. Use PNG, JPG, JPEG, GIF o WEBP.', 'error')
                return redirect(url_for('main.edit_product', id=id))
                
        product.name = name
        product.description = description
        product.price = price
        product.whatsapp_number = whatsapp_override if whatsapp_override else None
        
        db.session.commit()
        flash('Producto actualizado exitosamente.', 'success')
        return redirect(url_for('main.dashboard'))
        
    return render_template('product_form.html', title='Editar Producto', product=product)


@main_bp.route('/product/<int:id>/delete', methods=['POST'])
@login_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    
    # Check ownership
    if product.user_id != current_user.id:
        flash('No tienes permiso para eliminar este producto.', 'error')
        return redirect(url_for('main.dashboard'))
        
    # Delete image from filesystem if exists
    if product.image_filename:
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], product.image_filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception:
                pass
                
    db.session.delete(product)
    db.session.commit()
    flash('Producto eliminado exitosamente.', 'success')
    return redirect(url_for('main.dashboard'))


@main_bp.route('/buy/<int:id>')
def buy_product(id):
    product = Product.query.get_or_404(id)
    
    # Determine the whatsapp number
    # If the product has a specific override, use that. Otherwise use owner's whatsapp number.
    phone = product.whatsapp_number if product.whatsapp_number else product.owner.whatsapp_number
    sanitized_phone = sanitize_phone(phone)
    
    # Construct purchase message
    message = f"Hola, estoy interesado en comprar el producto '{product.name}' que vi en tu catálogo."
    if product.price:
        message += f" El precio listado es de ${product.price:.2f}."
    message += " ¿Sigue estando disponible?"
    
    encoded_message = urllib.parse.quote(message)
    whatsapp_url = f"https://wa.me/{sanitized_phone}?text={encoded_message}"
    
    return redirect(whatsapp_url)
