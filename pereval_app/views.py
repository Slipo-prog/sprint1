from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from .models import Pereval
from .serializers import PerevalCreateSerializer, PerevalSerializer, PerevalListSerializer
from .services import PerevalService
import logging

logger = logging.getLogger(__name__)


class PerevalViewSet(viewsets.GenericViewSet):
    queryset = Pereval.objects.all()

    @swagger_auto_schema(
        request_body=PerevalCreateSerializer,
        responses={201: 'Created', 400: 'Bad Request'}
    )
    def create(self, request):
        try:
            serializer = PerevalCreateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            pereval = serializer.save()

            return Response({
                'status': status.HTTP_201_CREATED,
                'message': 'Перевал успешно добавлен',
                'data': {
                    'id': pereval.id,
                    'status': pereval.status,
                    'title': pereval.title
                }
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

    def retrieve(self, request, pk=None):
        pereval = PerevalService.get_pereval_by_id(pk)
        if not pereval:
            return Response({
                'status': status.HTTP_404_NOT_FOUND,
                'message': 'Перевал не найден'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = PerevalSerializer(pereval)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='by-user')
    def get_by_user(self, request):
        email = request.query_params.get('email')
        if not email:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': 'Параметр email обязателен'
            }, status=status.HTTP_400_BAD_REQUEST)

        perevels = PerevalService.get_perevels_by_user_email(email)
        serializer = PerevalListSerializer(perevels, many=True)

        return Response({
            'status': status.HTTP_200_OK,
            'count': len(perevels),
            'data': serializer.data
        })