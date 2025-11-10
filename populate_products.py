"""
Script to populate the database with sample technology products
Run this after starting the server for the first time
"""
import requests
import json

# Sample tech products
products = [
    {
        "name": "MacBook Pro 16\" M3",
        "description": "Apple MacBook Pro with M3 Max chip, 16-inch Liquid Retina XDR display, 36GB RAM, 1TB SSD. Perfect for developers and content creators.",
        "price": 2999.99,
        "stock": 15,
        "category": "Laptops",
        "image_url": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=400"
    },
    {
        "name": "Dell XPS 15",
        "description": "Dell XPS 15 laptop with Intel Core i7, 32GB RAM, 1TB SSD, NVIDIA RTX 4060. Ideal for gaming and productivity.",
        "price": 1899.99,
        "stock": 20,
        "category": "Laptops",
        "image_url": "https://images.unsplash.com/photo-1593642632823-8f785ba67e45?w=400"
    },
    {
        "name": "iPhone 15 Pro Max",
        "description": "Apple iPhone 15 Pro Max with A17 Pro chip, 256GB storage, Titanium design, Pro camera system.",
        "price": 1199.99,
        "stock": 50,
        "category": "Smartphones",
        "image_url": "https://images.unsplash.com/photo-1592286927505-2fd9ac8a9e5f?w=400"
    },
    {
        "name": "Samsung Galaxy S24 Ultra",
        "description": "Samsung Galaxy S24 Ultra with Snapdragon 8 Gen 3, 512GB storage, S Pen included, 200MP camera.",
        "price": 1299.99,
        "stock": 35,
        "category": "Smartphones",
        "image_url": "https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=400"
    },
    {
        "name": "Sony WH-1000XM5",
        "description": "Premium wireless noise-cancelling headphones with industry-leading ANC, 30-hour battery life.",
        "price": 399.99,
        "stock": 100,
        "category": "Audio",
        "image_url": "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=400"
    },
    {
        "name": "AirPods Pro (2nd Gen)",
        "description": "Apple AirPods Pro with active noise cancellation, spatial audio, and USB-C charging.",
        "price": 249.99,
        "stock": 80,
        "category": "Audio",
        "image_url": "https://images.unsplash.com/photo-1606841837239-c5a1a4a07af7?w=400"
    },
    {
        "name": "iPad Pro 12.9\" M2",
        "description": "Apple iPad Pro with M2 chip, 12.9-inch Liquid Retina XDR display, 256GB, supports Apple Pencil.",
        "price": 1099.99,
        "stock": 25,
        "category": "Tablets",
        "image_url": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400"
    },
    {
        "name": "Apple Watch Series 9",
        "description": "Apple Watch Series 9 with always-on display, advanced health sensors, GPS, 45mm.",
        "price": 429.99,
        "stock": 60,
        "category": "Wearables",
        "image_url": "https://images.unsplash.com/photo-1579586337278-3befd40fd17a?w=400"
    },
    {
        "name": "LG 27\" 4K Monitor",
        "description": "LG UltraFine 4K monitor with USB-C, HDR10, perfect for MacBook users and professionals.",
        "price": 699.99,
        "stock": 30,
        "category": "Monitors",
        "image_url": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400"
    },
    {
        "name": "Logitech MX Master 3S",
        "description": "Advanced wireless mouse with MagSpeed scrolling, 8K DPI sensor, works on any surface.",
        "price": 99.99,
        "stock": 150,
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1527814050087-3793815479db?w=400"
    },
    {
        "name": "Keychron K8 Pro",
        "description": "Wireless mechanical keyboard with hot-swappable switches, RGB backlight, Mac/Windows compatible.",
        "price": 109.99,
        "stock": 75,
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400"
    },
    {
        "name": "Samsung T7 Shield 2TB",
        "description": "Rugged portable SSD with 1050MB/s read speed, IP65 rated, USB 3.2 Gen 2.",
        "price": 199.99,
        "stock": 90,
        "category": "Storage",
        "image_url": "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?w=400"
    }
]

def populate_products():
    """Populate the database with sample products"""
    print("Starting to populate products...")
    
    # First, create an admin user
    print("\n1. Creating admin user...")
    try:
        admin_response = requests.post(
            "http://localhost:8000/api/auth/register",
            json={
                "username": "admin",
                "email": "admin@easyshoping.com",
                "password": "admin123",
                "full_name": "Admin User"
            }
        )
        if admin_response.status_code == 201:
            print("✓ Admin user created successfully")
            print("  Username: admin")
            print("  Password: admin123")
            print("  NOTE: You need to manually set is_admin=1 in the database!")
        else:
            print(f"✗ Admin user creation failed or already exists")
    except Exception as e:
        print(f"✗ Error creating admin user: {e}")
    
    # Login as admin to get token
    print("\n2. Logging in as admin...")
    try:
        login_response = requests.post(
            "http://localhost:8000/api/auth/login",
            data={
                "username": "admin",
                "password": "admin123"
            }
        )
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print("✓ Login successful")
            
            # Create products
            print("\n3. Creating products...")
            headers = {"Authorization": f"Bearer {token}"}
            created_count = 0
            
            for product in products:
                try:
                    response = requests.post(
                        "http://localhost:8000/api/products/",
                        json=product,
                        headers=headers
                    )
                    if response.status_code == 201:
                        created_count += 1
                        print(f"  ✓ Created: {product['name']}")
                    else:
                        print(f"  ✗ Failed: {product['name']} - {response.status_code}")
                except Exception as e:
                    print(f"  ✗ Error creating {product['name']}: {e}")
            
            print(f"\n✓ Successfully created {created_count}/{len(products)} products!")
        else:
            print("✗ Login failed. Make sure admin user is created and is_admin=1 in database")
    except Exception as e:
        print(f"✗ Error during login: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("EasyShoping - Sample Products Populator")
    print("=" * 60)
    print("\nThis script will:")
    print("1. Create an admin user (admin/admin123)")
    print("2. Populate the database with 12 sample tech products")
    print("\nIMPORTANT: After running this script, you must manually")
    print("update the database to set is_admin=1 for the admin user:")
    print("  UPDATE users SET is_admin = 1 WHERE username = 'admin';")
    print("\n" + "=" * 60)
    
    input("\nPress Enter to continue...")
    populate_products()
    
    print("\n" + "=" * 60)
    print("Done! Visit http://localhost:8000/products to see the products")
    print("=" * 60)
