from rest_framework import serializers

from .models import Category, Product, Review


class CategorySerializer(serializers.ModelSerializer):
    products_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'products_count',
        ]

    def get_products_count(self, obj):
        return obj.product_set.count()

class ReviewSerializer(serializers.ModelSerializer):
    stars = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = '__all__'
   
class ProductSerializer(serializers.ModelSerializer):
    review_set = ReviewSerializer(many=True, read_only=True)
    rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'title',
            'description',
            'price',
            'category',
            'review_set',
            'rating',
        ]

    def get_rating(self, obj):
        reviews = obj.review_set.all()

        if not reviews:
            return 0

        total_stars = sum(review.stars for review in reviews)
        return round(total_stars / len(reviews), 2)