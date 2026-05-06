from db.database import SessionLocal 
from db.models import Product, Subscription, PriceHistory, User 
from scraper.book_scraper import get_product_details 
from utils.Alert_Utils.alert_service import should_alert 
from services.email_service.notifier import send_email

def run_tracker():
    db = SessionLocal()
    try:
        products = db.query(Product).all()

        for product in products:
            try:
                result = get_product_details(product.url)

                if not result:
                    print(f"Skipping (blocked or failed): {product.url}")
                    continue

                price, name = result
                if not product.name and name:
                    product.name = name

                if price:
                    db.add(PriceHistory(product_id=product.id, price=price))

                subs = db.query(Subscription).filter(
                    Subscription.product_id == product.id
                ).all()

                for sub in subs:
                    user = db.query(User).filter(User.id == sub.user_id).first()

                    if price and should_alert(sub, price):
                        send_email(
                            user.email,
                            "Price Alert 🚨",
                            f"{product.name}\n\nPrice dropped to: ₹{price}\nVisit link: {product.url}"
                        )
                        sub.last_notified_price = price

                if price:
                    product.last_price = price

                db.commit()
            except Exception as e:
                print("Error scraping:", e)
                db.rollback()

    finally:
        db.close()