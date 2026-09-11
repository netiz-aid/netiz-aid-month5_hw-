from rest_framework import serializers

from .models import Category, Product, Review


class CategorySerializer(serializers.ModelSerializer):
    name = serializers.CharField(
        error_messages={
            'blank': 'Название категории не может быть пустым.',
            'required': 'Название категории обязательно.',
        }
    )

    products_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            'id',
            'name',
            'products_count',
        ]

    def validate_name(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                'Название категории не может быть пустым.'
            )

        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                'Название категории должно содержать минимум 2 символа.'
            )

        return value

    def get_products_count(self, obj):
        return obj.product_set.count()

class ReviewSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
    queryset=Product.objects.all(),
    error_messages={
        'required': 'Товар обязателен.',
        'does_not_exist': 'Указанного товара не существует.',
        'null': 'Товар не может быть пустым.',
    })
    
    text = serializers.CharField(
        error_messages={
            'blank': 'Текст отзыва не может быть пустым.',
            'required': 'Текст отзыва обязателен.',
        }
    )

    stars = serializers.IntegerField(
        min_value=1,
        max_value=5,
        error_messages={
            'required': 'Оценка обязательна.',
            'invalid': 'Оценка должна быть целым числом от 1 до 5.',
            'min_value': 'Оценка не может быть меньше 1.',
            'max_value': 'Оценка не может быть больше 5.',
        }
    )

    class Meta:
        model = Review
        fields = '__all__'

    def validate_text(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError(
                'Текст отзыва должен содержать минимум 3 символа.'
            )

        return value


class ProductSerializer(serializers.ModelSerializer):
    title = serializers.CharField(
        error_messages={
            'blank': 'Название товара не может быть пустым.',
            'required': 'Название товара обязательно.',
        }
    )
    
    description = serializers.CharField(
    error_messages={
        'blank': 'Описание товара не может быть пустым.',
        'required': 'Описание товара обязательно.',
    })

    
    price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0,
        error_messages={
            'required': 'Цена обязательна.',
            'invalid': 'Введите корректную цену.',
            'min_value': 'Цена не может быть отрицательной.',
        })
    
    
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        error_messages={
            'required': 'Категория обязательна.',
            'does_not_exist': 'Указанной категории не существует.',
            'null': 'Категория не может быть пустой.',
        })
    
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

    def validate_title(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError(
                'Название товара должно содержать минимум 2 символа.'
            )
        return value


    def validate_description(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError('Описание товара должно содержать минимум 5 символов.')

        return value

    def get_rating(self, obj):
        reviews = obj.review_set.all()

        if not reviews:
            return 0

        total_stars = sum(review.stars for review in reviews)
        return round(total_stars / len(reviews), 2)
    