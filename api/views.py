from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Product
from .serializers import ProductSerializer
# We will import the scraper service later
from .services.scraper import scrape_product

class TrackProductView(APIView):
    def post(self, request):
        print("Received tracking request:", request.data)
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            # Check if product already exists for this user (simple logic for now)
            # Ideally we might want unique constraint on url+email or just update target price
            url = serializer.validated_data['url']
            email = serializer.validated_data['user_email']
            
            product, created = Product.objects.get_or_create(
                url=url, 
                user_email=email,
                defaults={'target_price': serializer.validated_data['target_price']}
            )
            
            if not created:
                product.target_price = serializer.validated_data['target_price']
                product.save()

            # Trigger initial scrape
            data = scrape_product(url)
            if data and data['price']:
                product.current_price = data['price']
                product.title = data['title'] or product.title
                product.save() 
            
            return Response({"message": "Tracking started", "product_id": product.id}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
