from django.db import models
import uuid

class Company(models.Model):
    """
    Model representing a company.
    """
    name = models.CharField(max_length=80, help_text='The name of the company.')
    unique_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, help_text='Unique identifier for the company.')
    owner = models.ForeignKey(
        'accounts.Staff',
        on_delete=models.CASCADE,
        null=True,
        related_name='owner_of_company',
        help_text='The owner of the company.'
    )
    staff = models.ManyToManyField(
        'accounts.Staff',
        related_name='staff_in_company',
        help_text='Staff members of the company.'
    )

    def __str__(self):
        return f"{self.name} ({self.unique_id})"

    class Meta:
        ordering = ['name']
        verbose_name = 'Company'
        verbose_name_plural = 'Companies'
