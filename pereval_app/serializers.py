from rest_framework import serializers
from django.utils import timezone
from .models import User, Pereval, PerevalImage, PerevalArea, ActivityType, StatusChoices


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'phone', 'fam', 'name', 'otc']

    def create(self, validated_data):
        email = validated_data.get('email')
        user, created = User.objects.get_or_create(
            email=email,
            defaults=validated_data
        )
        if not created:
            for key, value in validated_data.items():
                if key != 'email':
                    setattr(user, key, value)
            user.save()
        return user


class PerevalImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerevalImage
        fields = ['id', 'img', 'title', 'date_added']
        read_only_fields = ['id', 'date_added']


class PerevalCreateSerializer(serializers.Serializer):
    beauty_title = serializers.CharField(required=False, allow_blank=True)
    title = serializers.CharField(required=True)
    other_titles = serializers.CharField(required=False, allow_blank=True)
    connect = serializers.CharField(required=False, allow_blank=True)
    add_time = serializers.DateTimeField(required=False)

    user = UserSerializer(required=True)

    latitude = serializers.FloatField(required=True)
    longitude = serializers.FloatField(required=True)
    height = serializers.IntegerField(required=False, allow_null=True)

    winter_level = serializers.CharField(required=False, allow_blank=True)
    summer_level = serializers.CharField(required=False, allow_blank=True)
    autumn_level = serializers.CharField(required=False, allow_blank=True)
    spring_level = serializers.CharField(required=False, allow_blank=True)

    area_id = serializers.IntegerField(required=False, allow_null=True)
    activity_type_id = serializers.IntegerField(required=False, allow_null=True)

    def create(self, validated_data):
        from .services import PerevalService
        return PerevalService.create_pereval(validated_data)


class PerevalSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    images = PerevalImageSerializer(many=True, read_only=True)

    class Meta:
        model = Pereval
        fields = '__all__'


class PerevalListSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email')
    full_name = serializers.CharField(source='user.full_name')

    class Meta:
        model = Pereval
        fields = ['id', 'title', 'beauty_title', 'status', 'user_email', 'full_name', 'date_added']