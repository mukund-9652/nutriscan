from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Product
from .serializers import ProductSerializer
from .services import lookup_openfoodfacts, get_personal_verdict


@api_view(['GET'])
def scan_product(request, barcode):
    product = Product.objects.filter(barcode=barcode).first()
    if not product:
        product = lookup_openfoodfacts(barcode)
    if not product:
        return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

    data = ProductSerializer(product).data
    data['verdict'] = get_personal_verdict(product, request.user)
    return Response(data)


@api_view(['GET'])
def search_products(request):
    q = request.query_params.get('q', '')
    if len(q) < 2:
        return Response({'error': 'Query too short'}, status=status.HTTP_400_BAD_REQUEST)
    products = Product.objects.filter(name__icontains=q)[:20]
    return Response(ProductSerializer(products, many=True).data)
