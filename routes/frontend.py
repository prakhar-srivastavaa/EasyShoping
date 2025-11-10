from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db
from models.product import Product
from schemas.product import ProductCreate, ProductUpdate
from utils.auth import get_current_active_user, get_current_admin_user
from utils.session import get_current_user_from_cookie, set_session_cookie, clear_session_cookie
from models.user import User
import os
from pathlib import Path

router = APIRouter()

# Get the templates directory path (works for both normal run and tests)
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    current_username = get_current_user_from_cookie(request)
    current_user = None
    if current_username:
        current_user = db.query(User).filter(User.username == current_username).first()
    return templates.TemplateResponse("home.html", {
        "request": request,
        "current_user": current_user
    })

@router.get("/products", response_class=HTMLResponse)
async def products_page(request: Request, db: Session = Depends(get_db)):
    current_username = get_current_user_from_cookie(request)
    current_user = None
    if current_username:
        current_user = db.query(User).filter(User.username == current_username).first()
    products = db.query(Product).all()
    return templates.TemplateResponse("products.html", {
        "request": request,
        "products": products,
        "current_user": current_user
    })

@router.get("/products/{product_id}", response_class=HTMLResponse)
async def product_detail(request: Request, product_id: int, db: Session = Depends(get_db)):
    current_username = get_current_user_from_cookie(request)
    current_user = None
    if current_username:
        current_user = db.query(User).filter(User.username == current_username).first()
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return templates.TemplateResponse("product_detail.html", {
        "request": request,
        "product": product,
        "current_user": current_user
    })

@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, success: str = None):
    return templates.TemplateResponse("login.html", {
        "request": request,
        "success": success
    })

@router.post("/login")
async def login_form(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    from utils.auth import authenticate_user
    
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Incorrect username or password"
        })
    
    response = RedirectResponse(url="/products", status_code=303)
    set_session_cookie(response, username)
    return response

@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=303)
    clear_session_cookie(response)
    return response

@router.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_page(request: Request):
    return templates.TemplateResponse("forgot_password.html", {"request": request})

@router.post("/forgot-password")
async def forgot_password_form(
    request: Request,
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    from utils.session import create_session_token
    
    user = db.query(User).filter(User.email == email).first()
    if user:
        # Generate reset token
        reset_token = create_session_token(f"reset:{user.username}")
        # In production, send email with reset link
        # For now, show the link directly (ONLY FOR DEVELOPMENT)
        reset_link = f"http://localhost:8000/reset-password/{reset_token}"
        return templates.TemplateResponse("forgot_password.html", {
            "request": request,
            "success": f"Password reset link (DEVELOPMENT ONLY): {reset_link}",
            "reset_link": reset_link
        })
    return templates.TemplateResponse("forgot_password.html", {
        "request": request,
        "success": "If an account exists with this email, you will receive a password reset link."
    })

@router.get("/reset-password/{token}", response_class=HTMLResponse)
async def reset_password_page(request: Request, token: str):
    return templates.TemplateResponse("reset_password.html", {
        "request": request,
        "token": token
    })

@router.post("/reset-password/{token}")
async def reset_password_form(
    request: Request,
    token: str,
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    from utils.session import verify_session_token
    from utils.auth import get_password_hash
    
    if new_password != confirm_password:
        return templates.TemplateResponse("reset_password.html", {
            "request": request,
            "token": token,
            "error": "Passwords do not match"
        })
    
    # Verify token
    token_data = verify_session_token(token, max_age=3600)  # 1 hour expiry
    if not token_data or not token_data.startswith("reset:"):
        return templates.TemplateResponse("reset_password.html", {
            "request": request,
            "token": token,
            "error": "Invalid or expired reset link"
        })
    
    username = token_data.split(":", 1)[1]
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return templates.TemplateResponse("reset_password.html", {
            "request": request,
            "token": token,
            "error": "User not found"
        })
    
    # Update password
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    return RedirectResponse(url="/login?success=Password reset successful! Please login with your new password.", status_code=303)

@router.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request, success: str = None, error: str = None, db: Session = Depends(get_db)):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.username == current_username).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    
    return templates.TemplateResponse("profile.html", {
        "request": request,
        "user": user,
        "current_user": user,
        "success": success,
        "error": error
    })

@router.get("/profile/edit", response_class=HTMLResponse)
async def profile_edit_page(request: Request, db: Session = Depends(get_db)):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.username == current_username).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    
    return templates.TemplateResponse("profile_edit.html", {
        "request": request,
        "user": user,
        "current_user": user
    })

@router.post("/profile/edit")
async def profile_edit_form(
    request: Request,
    email: str = Form(...),
    full_name: str = Form(None),
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.username == current_username).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    
    # Check if email is already taken by another user
    existing_user = db.query(User).filter(User.email == email, User.id != user.id).first()
    if existing_user:
        return templates.TemplateResponse("profile_edit.html", {
            "request": request,
            "user": user,
            "current_user": user,
            "error": "Email already in use by another account"
        })
    
    user.email = email
    user.full_name = full_name
    db.commit()
    
    return RedirectResponse(url="/profile?success=Profile updated successfully!", status_code=303)

@router.post("/profile/change-password")
async def change_password_form(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    from utils.auth import verify_password, get_password_hash
    
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    
    user = db.query(User).filter(User.username == current_username).first()
    if not user:
        return RedirectResponse(url="/login", status_code=303)
    
    # Verify current password
    if not verify_password(current_password, user.hashed_password):
        return RedirectResponse(url="/profile?error=Current password is incorrect", status_code=303)
    
    # Check if new passwords match
    if new_password != confirm_password:
        return RedirectResponse(url="/profile?error=New passwords do not match", status_code=303)
    
    # Update password
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    return RedirectResponse(url="/profile?success=Password changed successfully!", status_code=303)

@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register")
async def register_form(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(None),
    db: Session = Depends(get_db)
):
    from utils.auth import get_password_hash
    
    # Check if user exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Email already registered"
        })
    
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Username already taken"
        })
    
    # Create new user
    hashed_password = get_password_hash(password)
    new_user = User(
        email=email,
        username=username,
        full_name=full_name,
        hashed_password=hashed_password
    )
    db.add(new_user)
    db.commit()
    
    return RedirectResponse(url="/login?success=Registration successful! Please login.", status_code=303)

# Admin routes
@router.get("/admin/products/new", response_class=HTMLResponse)
async def new_product_page(
    request: Request,
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    current_user = db.query(User).filter(User.username == current_username).first()
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    return templates.TemplateResponse("product_form.html", {
        "request": request,
        "current_user": current_user
    })

@router.post("/admin/products/new")
async def create_product_form(
    request: Request,
    name: str = Form(...),
    description: str = Form(None),
    price: float = Form(...),
    stock: int = Form(...),
    category: str = Form(None),
    image_url: str = Form(None),
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    current_user = db.query(User).filter(User.username == current_username).first()
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    product = Product(
        name=name,
        description=description,
        price=price,
        stock=stock,
        category=category,
        image_url=image_url
    )
    db.add(product)
    db.commit()
    return RedirectResponse(url="/products", status_code=303)

@router.get("/admin/products/{product_id}/edit", response_class=HTMLResponse)
async def edit_product_page(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    current_user = db.query(User).filter(User.username == current_username).first()
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return templates.TemplateResponse("product_form.html", {
        "request": request,
        "product": product,
        "current_user": current_user
    })

@router.post("/admin/products/{product_id}/edit")
async def update_product_form(
    request: Request,
    product_id: int,
    name: str = Form(...),
    description: str = Form(None),
    price: float = Form(...),
    stock: int = Form(...),
    category: str = Form(None),
    image_url: str = Form(None),
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    current_user = db.query(User).filter(User.username == current_username).first()
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product.name = name
    product.description = description
    product.price = price
    product.stock = stock
    product.category = category
    product.image_url = image_url
    
    db.commit()
    return RedirectResponse(url="/products", status_code=303)

@router.post("/admin/products/{product_id}/delete")
async def delete_product_form(
    request: Request,
    product_id: int,
    db: Session = Depends(get_db)
):
    current_username = get_current_user_from_cookie(request)
    if not current_username:
        return RedirectResponse(url="/login", status_code=303)
    current_user = db.query(User).filter(User.username == current_username).first()
    if not current_user or not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    return RedirectResponse(url="/products", status_code=303)
