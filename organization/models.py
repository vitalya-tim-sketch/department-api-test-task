from django.db import models
from django.core.validators import MinLengthValidator

class Department(models.Model):
    name = models.CharField(max_length=200,
                            validators=[MinLengthValidator(1)],
                            verbose_name='Название')
    parent_id = models.ForeignKey('self',
                                  on_delete=models.CASCADE,
                                  null=True,
                                  blank=True,
                                  related_name='children',
                                  verbose_name='Родительское подразделение')
    created_at = models.DateTimeField(auto_now_add=True,
                                      verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Подразделение'
        verbose_name_plural = 'Подразделения'
        unique_together = ['parent_id', 'name']

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if self.name:
            self.name = self.name.strip()
        super().save(*args, **kwargs)
    
    def is_ancestor_of(self, other):
        current = other.parent_id
        while current:
            if current == self:
                return True
            current = current.parent_id
        return False


class Employee(models.Model):
    department = models.ForeignKey(
        Department, 
        on_delete=models.CASCADE, 
        related_name='employees',
        verbose_name='Подразделение'
    )
    full_name = models.CharField(max_length=200,
                                 validators=[MinLengthValidator(1)],
                                 verbose_name='ФИО')
    position = models.CharField(max_length=200,
                                validators=[MinLengthValidator(1)],
                                verbose_name='Должность')
    hired_at = models.DateField(null=True,
                                blank=True,
                                verbose_name='Дата приёма')
    created_at = models.DateTimeField(auto_now_add=True,
                                      verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return f"{self.full_name} - {self.position}"