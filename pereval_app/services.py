from django.db import transaction
from django.utils import timezone
from .models import User, Pereval, StatusChoices
import logging

logger = logging.getLogger(__name__)


class PerevalService:
    @staticmethod
    @transaction.atomic
    def create_pereval(data):
        try:
            user_data = data.pop('user')
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults=user_data
            )
            if not created:
                for key, value in user_data.items():
                    if value and key != 'email':
                        setattr(user, key, value)
                user.save()

            pereval = Pereval.objects.create(
                user=user,
                title=data.get('title'),
                beauty_title=data.get('beauty_title', ''),
                other_titles=data.get('other_titles', ''),
                connect=data.get('connect', ''),
                latitude=data.get('latitude'),
                longitude=data.get('longitude'),
                height=data.get('height'),
                winter_level=data.get('winter_level', ''),
                summer_level=data.get('summer_level', ''),
                autumn_level=data.get('autumn_level', ''),
                spring_level=data.get('spring_level', ''),
                add_time=data.get('add_time', timezone.now()),
                status=StatusChoices.NEW,
            )

            logger.info(f"Created pereval {pereval.id} by user {user.email}")
            return pereval

        except Exception as e:
            logger.error(f"Error creating pereval: {str(e)}")
            raise

    @staticmethod
    def get_pereval_by_id(pereval_id):
        try:
            return Pereval.objects.select_related('user').prefetch_related('images').get(id=pereval_id)
        except Pereval.DoesNotExist:
            return None

    @staticmethod
    def get_perevels_by_user_email(email):
        return Pereval.objects.filter(user__email=email).order_by('-date_added')