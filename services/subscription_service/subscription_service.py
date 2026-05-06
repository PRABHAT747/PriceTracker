from db.database import SessionLocal
from db.models import User, Product, Subscription
from utils.validations.url_validations import is_valid_url
from services.email_service.notifier import send_email

def create_subscription(email, url, target_price, name = None):
    db = SessionLocal()
    try:
        if not is_valid_url(url):
            send_email(
                email,
                "Invalid URL",
                "Please provide a valid URL"
            )
            return {"error": "Invalid URL"}
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(email=email)
            db.add(user)
            db.commit()
        product = db.query(Product).filter(Product.url == url).first()

        if not product:
            product = Product(url=url, name=name)
            db.add(product)
            db.commit()
        else:
            if not product.name and name:
                product.name = name
        existing = db.query(Subscription).filter(
            Subscription.user_id == user.id,
            Subscription.product_id == product.id
        ).first()
        if existing:
            existing.target_price = target_price
        else:
            sub = Subscription(
                user_id=user.id,
                product_id=product.id,
                target_price=target_price
            )
            db.add(sub)
        db.commit()
        print("Subscription saved - You will be notified when the prices go down")
        return {"message": "Subscription saved - You will be notified when the prices go down"}

    finally:
        db.close()

def delete_subscription(email, url):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        product = db.query(Product).filter(Product.url == url).first()

        if not user or not product:
            return {"error": "Subscription entry not found"}

        sub = db.query(Subscription).filter(
            Subscription.user_id == user.id,
            Subscription.product_id == product.id
        ).first()

        if not sub:
            return {"error": "Subscription not found"}

        db.delete(sub)
        db.commit()

        other_subs = db.query(Subscription).filter(Subscription.product_id == product.id).count()
        if other_subs == 0:
            db.delete(product)
            db.commit()

        return {"message": "Subscription removed and product cleaned up"}
    finally:
        db.close()
