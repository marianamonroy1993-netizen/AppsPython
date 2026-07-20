import os
from app import create_app, db
from app.models import User, Product

app = create_app()

# Auto-initialize database and seed with sample data if empty
with app.app_context():
    db.create_all()
    
    # Check if there are users
    if not User.query.first():
        print("Initializing database with demo vendor and sample products...")
        
        # Create a demo vendor
        demo_vendor = User(
            username="demo",
            whatsapp_number="573001234567"  # Example number
        )
        demo_vendor.set_password("password123")
        db.session.add(demo_vendor)
        db.session.commit()
        
        # Create sample products
        sample_products = [
            Product(
                name="Laptop Premium Ultrabook",
                description="Procesador de última generación, 16GB RAM, 512GB SSD. Pantalla 4K IPS de 14 pulgadas. Cuerpo de aluminio ultraligero.",
                price=1299.99,
                user_id=demo_vendor.id
            ),
            Product(
                name="Auriculares Inalámbricos Pro ANC",
                description="Cancelación activa de ruido inteligente, audio espacial de alta fidelidad y batería con duración de hasta 30 horas continuas.",
                price=249.99,
                user_id=demo_vendor.id
            ),
            Product(
                name="Smartwatch Sport Elite",
                description="Monitor de ritmo cardíaco continuo, GPS integrado, resistente al agua hasta 50m. Pantalla AMOLED siempre activa.",
                price=199.99,
                user_id=demo_vendor.id
            )
        ]
        db.session.add_all(sample_products)
        db.session.commit()
        print("Database seeding completed.")

if __name__ == '__main__':
    # Start development server
    app.run(debug=True)