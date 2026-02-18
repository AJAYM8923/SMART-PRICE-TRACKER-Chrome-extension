from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from api.models import Product, PriceHistory
from api.services.scraper import scrape_product
from django.conf import settings
import time

class Command(BaseCommand):
    help = 'Checks current prices and sends alerts'

    def handle(self, *args, **options):
        products = Product.objects.filter(is_active=True)
        for product in products:
            self.stdout.write(f"Checking {product.title}...")
            data = scrape_product(product.url)
            
            if data and data['price']:
                current_price = data['price']
                
                # Update product
                product.current_price = current_price
                product.title = data['title'] or product.title
                product.save()
                
                # Log history
                PriceHistory.objects.create(product=product, price=current_price)
                
                # Check alert
                if current_price <= product.target_price:
                    self.send_alert(product)
            
            time.sleep(2) # Be polite to servers

    def send_alert(self, product):
        subject = f"Price Alert: {product.title}"
        message = f"Good news! The price for {product.title} has dropped to {product.current_price}. \nLink: {product.url}"
        recipient_list = [product.user_email]
        
        try:
            send_mail(subject, message, settings.EMAIL_HOST_USER, recipient_list)
            self.stdout.write(self.style.SUCCESS(f"Email sent to {product.user_email}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to send email: {e}"))
