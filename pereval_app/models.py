from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class StatusChoices(models.TextChoices):
    NEW = 'new', 'Новый'
    PENDING = 'pending', 'На модерации'
    ACCEPTED = 'accepted', 'Принят'
    REJECTED = 'rejected', 'Отклонен'


class ActivityType(models.Model):
    title = models.CharField('Название', max_length=255)

    class Meta:
        db_table = 'spr_activities_types'
        verbose_name = 'Тип активности'
        verbose_name_plural = 'Типы активностей'

    def __str__(self):
        return self.title


class PerevalArea(models.Model):
    id_parent = models.IntegerField('ID родителя', default=0)
    title = models.CharField('Название', max_length=255)

    class Meta:
        db_table = 'pereval_areas'
        verbose_name = 'Район перевала'
        verbose_name_plural = 'Районы перевалов'

    def __str__(self):
        return self.title


class User(models.Model):
    email = models.EmailField('Email', unique=True, max_length=255)
    phone = models.CharField('Телефон', max_length=20)
    fam = models.CharField('Фамилия', max_length=100)
    name = models.CharField('Имя', max_length=100)
    otc = models.CharField('Отчество', max_length=100, blank=True, null=True)

    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.fam} {self.name} ({self.email})"

    @property
    def full_name(self):
        if self.otc:
            return f"{self.fam} {self.name} {self.otc}"
        return f"{self.fam} {self.name}"


class Pereval(models.Model):
    beauty_title = models.CharField('Красивое название', max_length=255, blank=True, null=True)
    title = models.CharField('Название', max_length=255)
    other_titles = models.TextField('Другие названия', blank=True, null=True)
    connect = models.TextField('Соединение', blank=True, null=True)

    latitude = models.FloatField('Широта',
                                 validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.FloatField('Долгота',
                                  validators=[MinValueValidator(-180), MaxValueValidator(180)])
    height = models.IntegerField('Высота (м)', blank=True, null=True,
                                 validators=[MinValueValidator(0)])

    winter_level = models.CharField('Зимний уровень', max_length=10, blank=True, null=True)
    summer_level = models.CharField('Летний уровень', max_length=10, blank=True, null=True)
    autumn_level = models.CharField('Осенний уровень', max_length=10, blank=True, null=True)
    spring_level = models.CharField('Весенний уровень', max_length=10, blank=True, null=True)

    status = models.CharField(
        'Статус',
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.NEW
    )

    add_time = models.DateTimeField('Время добавления', default=timezone.now)
    date_added = models.DateTimeField('Дата добавления в БД', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='perevels',
        verbose_name='Пользователь'
    )
    activity_type = models.ForeignKey(
        ActivityType,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perevels',
        verbose_name='Тип активности'
    )
    area = models.ForeignKey(
        PerevalArea,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perevels',
        verbose_name='Район'
    )

    class Meta:
        db_table = 'pereval_added'
        verbose_name = 'Перевал'
        verbose_name_plural = 'Перевалы'
        ordering = ['-date_added']

    def __str__(self):
        return f"{self.title} ({self.user.full_name})"

    def can_edit(self):
        return self.status == StatusChoices.NEW


class PerevalImage(models.Model):
    pereval = models.ForeignKey(
        Pereval,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Перевал'
    )
    img = models.ImageField(
        'Изображение',
        upload_to='pereval_images/%Y/%m/%d/',
        max_length=500
    )
    title = models.CharField('Название', max_length=255, blank=True, null=True)
    date_added = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        db_table = 'pereval_images'
        verbose_name = 'Изображение перевала'
        verbose_name_plural = 'Изображения перевалов'

    def __str__(self):
        return f"Image for {self.pereval.title}"